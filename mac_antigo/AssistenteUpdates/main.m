/*
 * Assistente de Updates - janela nativa para o Mac antigo (Mac OS X 10.2 a 10.5, PowerPC).
 *
 * A janela so mostra e acompanha. Quem decide a ordem e instala e o INSTALAR_<versao>.command
 * que o app do projeto (no Mac novo) grava junto com os updates, a partir dos proprios pacotes:
 *   sh INSTALAR_10.3_Panther.command --lista        -> o que ha para instalar (uma linha por item)
 *   sh INSTALAR_10.3_Panther.command --automatico   -> instala, com marcas @@ITEM/@@OK/@@FIM
 *
 * Feito para compilar no proprio Mac antigo, com o gcc das ferramentas de desenvolvedor da Apple
 * (Xcode 1.x/2.x/3.x ou Developer Tools de 2002): Objective-C 1.0, sem propriedades, sem "for
 * ... in", sem blocos e so com APIs que ja existiam no 10.2. Veja ../compilar_assistente.command.
 * O texto com acento usa T("..."): constantes @"..." com acento nao funcionam no gcc antigo.
 */
#import <Cocoa/Cocoa.h>
#import <Security/Authorization.h>
/* No 10.2/10.3 o Authorization.h nao traz kAuthorizationRightExecute (fica em
 * AuthorizationTags.h; o Xcode atual ja o inclui, por isso o teste do GitHub nao pegava).
 * Definido aqui, com o valor documentado, para nao depender de outro arquivo existir. */
#ifndef kAuthorizationRightExecute
#define kAuthorizationRightExecute "system.privilege.admin"
#endif
#include <stdio.h>
#include <string.h>

#define T(s) [NSString stringWithUTF8String:(s)]
#define LOG_INSTALACAO @"/Library/Logs/MacOSXUpdatesInstaller.log"

@interface Assistente : NSObject
{
    NSWindow *janela;
    NSTextField *lblSistema;
    NSTextField *campoPasta;
    NSTextField *lblStatus;
    NSTextField *lblDetalhe;
    NSTableView *tabela;
    NSProgressIndicator *barra;
    NSButton *chkOpcionais;
    NSButton *btnPasta;
    NSButton *btnGuia;
    NSButton *btnInstalar;

    NSMutableArray *itens;
    NSString *versaoOS;
    NSString *buildOS;
    NSString *versaoCurta;
    NSString *versaoFinal;
    NSString *modo;
    NSString *pasta;
    NSString *script;
    NSString *mensagemFim;
    BOOL instalando;
    int codigoFim;
}
- (void)carregarPasta:(NSString *)dir;
- (void)lerLista;
- (void)escolherPasta:(id)sender;
- (void)verPassoAPasso:(id)sender;
- (void)instalar:(id)sender;
@end

static NSTextField *rotulo(NSRect r, NSString *texto)
{
    NSTextField *t = [[NSTextField alloc] initWithFrame:r];
    [t setEditable:NO];
    [t setSelectable:NO];
    [t setBezeled:NO];
    [t setDrawsBackground:NO];
    [t setStringValue:texto];
    return t;
}

static NSButton *botao(NSRect r, NSString *titulo, id alvo, SEL acao)
{
    NSButton *b = [[NSButton alloc] initWithFrame:r];
    [b setTitle:titulo];
    [b setBezelStyle:NSRoundedBezelStyle];
    [b setTarget:alvo];
    [b setAction:acao];
    return b;
}

static NSString *textoDeDados(NSData *d)
{
    NSString *s = [[[NSString alloc] initWithData:d encoding:NSUTF8StringEncoding] autorelease];
    if (s == nil) {
        s = [[[NSString alloc] initWithData:d encoding:NSMacOSRomanStringEncoding] autorelease];
    }
    return s ? s : @"";
}

@implementation Assistente

- (void)applicationDidFinishLaunching:(NSNotification *)n
{
    NSDictionary *sys = [NSDictionary dictionaryWithContentsOfFile:
                         @"/System/Library/CoreServices/SystemVersion.plist"];
    NSArray *partes;
    NSView *v;
    NSScrollView *rolagem;
    NSTableColumn *c;
    NSString *inicial;

    itens = [[NSMutableArray alloc] init];
    versaoOS = [[sys objectForKey:@"ProductVersion"] retain];
    buildOS = [[sys objectForKey:@"ProductBuildVersion"] retain];
    if (versaoOS == nil) versaoOS = [@"?" retain];
    if (buildOS == nil) buildOS = [@"?" retain];
    partes = [versaoOS componentsSeparatedByString:@"."];
    if ([partes count] >= 2) {
        versaoCurta = [[NSString stringWithFormat:@"%@.%@", [partes objectAtIndex:0],
                        [partes objectAtIndex:1]] retain];
    } else {
        versaoCurta = [versaoOS retain];
    }

    janela = [[NSWindow alloc] initWithContentRect:NSMakeRect(120, 120, 800, 540)
                                         styleMask:(NSTitledWindowMask | NSClosableWindowMask |
                                                    NSMiniaturizableWindowMask)
                                           backing:NSBackingStoreBuffered
                                             defer:NO];
    [janela setTitle:T("Assistente de Updates — Mac OS X")];
    v = [janela contentView];

    lblSistema = rotulo(NSMakeRect(20, 500, 760, 22),
                        [NSString stringWithFormat:T("Este Mac: Mac OS X %@ (build %@)"),
                         versaoOS, buildOS]);
    [lblSistema setFont:[NSFont boldSystemFontOfSize:14]];
    [v addSubview:lblSistema];
    [v addSubview:rotulo(NSMakeRect(20, 476, 760, 20),
        T("Os updates vêm do Mac novo (pendrive, disco ou Compartilhar na Rede), "
          "junto com o INSTALAR_….command."))];

    campoPasta = [[NSTextField alloc] initWithFrame:NSMakeRect(20, 440, 560, 24)];
    [campoPasta setEditable:NO];
    [v addSubview:campoPasta];
    btnPasta = botao(NSMakeRect(590, 436, 192, 32), T("Escolher Pasta…"),
                     self, @selector(escolherPasta:));
    [v addSubview:btnPasta];

    rolagem = [[NSScrollView alloc] initWithFrame:NSMakeRect(20, 140, 760, 285)];
    [rolagem setHasVerticalScroller:YES];
    [rolagem setBorderType:NSBezelBorder];
    tabela = [[NSTableView alloc] initWithFrame:NSMakeRect(0, 0, 742, 285)];
    c = [[NSTableColumn alloc] initWithIdentifier:@"nome"];
    [[c headerCell] setStringValue:T("Pacote, na ordem de instalação")];
    [c setWidth:330];
    [tabela addTableColumn:c];
    c = [[NSTableColumn alloc] initWithIdentifier:@"tipo"];
    [[c headerCell] setStringValue:@"Tipo"];
    [c setWidth:90];
    [tabela addTableColumn:c];
    c = [[NSTableColumn alloc] initWithIdentifier:@"situacao"];
    [[c headerCell] setStringValue:T("Situação")];
    [c setWidth:300];
    [tabela addTableColumn:c];
    [tabela setDataSource:self];
    [rolagem setDocumentView:tabela];
    [v addSubview:rolagem];

    chkOpcionais = [[NSButton alloc] initWithFrame:NSMakeRect(20, 108, 760, 22)];
    [chkOpcionais setButtonType:NSSwitchButton];
    [chkOpcionais setTitle:T("Instalar também os opcionais (programas e drivers: só se você os usa)")];
    [v addSubview:chkOpcionais];

    lblStatus = rotulo(NSMakeRect(20, 80, 560, 20), @"");
    [v addSubview:lblStatus];
    lblDetalhe = rotulo(NSMakeRect(20, 60, 760, 18), @"");
    [lblDetalhe setTextColor:[NSColor grayColor]];
    [lblDetalhe setFont:[NSFont systemFontOfSize:11]];
    [v addSubview:lblDetalhe];
    barra = [[NSProgressIndicator alloc] initWithFrame:NSMakeRect(590, 80, 190, 18)];
    [barra setIndeterminate:NO];
    [barra setMinValue:0];
    [barra setMaxValue:1];
    [barra setDoubleValue:0];
    [v addSubview:barra];

    btnGuia = botao(NSMakeRect(20, 14, 240, 34), T("Ver Passo a Passo"),
                    self, @selector(verPassoAPasso:));
    [v addSubview:btnGuia];
    btnInstalar = botao(NSMakeRect(500, 14, 282, 34), T("Instalar Tudo Agora"),
                        self, @selector(instalar:));
    [btnInstalar setKeyEquivalent:@"\r"];
    [v addSubview:btnInstalar];

    /* Pasta inicial: a do proprio Assistente; senao, a ultima usada. */
    inicial = [[[NSBundle mainBundle] bundlePath] stringByDeletingLastPathComponent];
    [self carregarPasta:inicial];
    if (script == nil) {
        NSString *ultima = [[NSUserDefaults standardUserDefaults] stringForKey:@"pasta"];
        if (ultima != nil) [self carregarPasta:ultima];
    }
    [janela makeKeyAndOrderFront:nil];
}

- (BOOL)applicationShouldTerminateAfterLastWindowClosed:(NSApplication *)app
{
    return YES;
}

- (NSApplicationTerminateReply)applicationShouldTerminate:(NSApplication *)app
{
    if (instalando) {
        NSRunAlertPanel(T("A instalação está em andamento"),
                        T("Espere terminar: sair agora pode deixar o sistema pela metade."),
                        @"OK", nil, nil);
        return NSTerminateCancel;
    }
    return NSTerminateNow;
}

/* INSTALAR_<versao curta>_*.command na pasta (ou INSTALAR_<versao>.command). */
- (NSString *)acharScriptEm:(NSString *)dir
{
    NSArray *nomes = [[NSFileManager defaultManager] directoryContentsAtPath:dir];
    NSString *com_ = [NSString stringWithFormat:@"INSTALAR_%@_", versaoCurta];
    NSString *exato = [NSString stringWithFormat:@"INSTALAR_%@.command", versaoCurta];
    unsigned i;
    for (i = 0; i < [nomes count]; i++) {
        NSString *nome = [nomes objectAtIndex:i];
        if (([nome hasPrefix:com_] && [nome hasSuffix:@".command"]) || [nome isEqualToString:exato]) {
            return [dir stringByAppendingPathComponent:nome];
        }
    }
    return nil;
}

- (void)carregarPasta:(NSString *)dir
{
    NSString *achado = [self acharScriptEm:dir];
    [dir retain];
    [pasta release];
    pasta = dir;
    [achado retain];
    [script release];
    script = achado;
    [campoPasta setStringValue:dir];
    [itens removeAllObjects];
    [versaoFinal release];
    versaoFinal = nil;
    [modo release];
    modo = nil;
    if (script == nil) {
        [lblStatus setStringValue:[NSString stringWithFormat:
            T("Esta pasta não tem o INSTALAR_%@_….command."), versaoCurta]];
        [lblDetalhe setStringValue:T("No Mac novo, clique em Ver o Que Instalar e traga a pasta "
                                     "inteira; ou clique em Escolher Pasta.")];
        [btnInstalar setEnabled:NO];
        [tabela reloadData];
        return;
    }
    [[NSUserDefaults standardUserDefaults] setObject:dir forKey:@"pasta"];
    [self lerLista];
}

- (void)lerLista
{
    NSTask *t = [[[NSTask alloc] init] autorelease];
    NSPipe *p = [NSPipe pipe];
    NSArray *linhas;
    NSString *texto;
    unsigned i;
    int pendentes = 0;
    BOOL errada = NO;

    [itens removeAllObjects];
    [t setLaunchPath:@"/bin/sh"];
    [t setArguments:[NSArray arrayWithObjects:script, @"--lista", nil]];
    [t setStandardOutput:p];
    [t setStandardError:[NSFileHandle fileHandleWithNullDevice]];
    [t launch];
    texto = textoDeDados([[p fileHandleForReading] readDataToEndOfFile]);
    [t waitUntilExit];

    linhas = [texto componentsSeparatedByString:@"\n"];
    for (i = 0; i < [linhas count]; i++) {
        NSArray *c = [[linhas objectAtIndex:i] componentsSeparatedByString:@"\t"];
        NSString *tipo = [c count] ? [c objectAtIndex:0] : @"";
        if ([tipo isEqualToString:@"SISTEMA"] && [c count] >= 5) {
            [versaoFinal release];
            versaoFinal = [[c objectAtIndex:3] retain];
            [modo release];
            modo = [[c objectAtIndex:4] retain];
        } else if ([tipo isEqualToString:@"ERRO"]) {
            errada = YES;
        } else if ([tipo isEqualToString:@"ITEM"] && [c count] >= 8) {
            NSMutableDictionary *d = [NSMutableDictionary dictionary];
            NSString *fase = [c objectAtIndex:1];
            BOOL essencial = [[c objectAtIndex:2] isEqualToString:@"1"];
            BOOL feito = [[c objectAtIndex:7] isEqualToString:@"1"];
            BOOL achado = [(NSString *)[c objectAtIndex:6] length] > 0;
            NSString *situacao;
            [d setObject:fase forKey:@"fase"];
            [d setObject:[c objectAtIndex:3] forKey:@"id"];
            [d setObject:[c objectAtIndex:4] forKey:@"nome"];
            [d setObject:(essencial ? T("Essencial") : @"Opcional") forKey:@"tipo"];
            if ([fase isEqualToString:@"manual"]) {
                situacao = T("Fazer à mão (firmware ou imagem antiga)");
                [d setObject:T("À mão") forKey:@"tipo"];
            } else if (feito) {
                situacao = T("Já instalado");
            } else if (!achado) {
                situacao = T("Falta nesta pasta");
                pendentes++;
            } else {
                situacao = T("Pronto para instalar");
                pendentes++;
            }
            [d setObject:situacao forKey:@"situacao"];
            [itens addObject:d];
        }
    }
    [tabela reloadData];
    [barra setDoubleValue:0];
    [lblDetalhe setStringValue:[NSString stringWithFormat:T("Instalador: %@"),
                                [script lastPathComponent]]];
    if (errada) {
        [lblStatus setStringValue:T("Este INSTALAR é de outra versão do Mac OS X.")];
        [btnInstalar setEnabled:NO];
    } else if (modo != nil && [modo isEqualToString:@"guiado"]) {
        [lblStatus setStringValue:[NSString stringWithFormat:
            T("No Mac OS X %@ não há instalação automática: abra o INSTALAR no Terminal."),
            versaoOS]];
        [btnInstalar setEnabled:NO];
    } else if (pendentes == 0) {
        [lblStatus setStringValue:T("Tudo desta lista já está instalado.")];
        [btnInstalar setEnabled:NO];
    } else {
        [lblStatus setStringValue:[NSString stringWithFormat:
            T("%d pacote(s) para instalar."), pendentes]];
        [btnInstalar setEnabled:YES];
    }
}

- (int)numberOfRowsInTableView:(NSTableView *)tv
{
    return [itens count];
}

- (id)tableView:(NSTableView *)tv objectValueForTableColumn:(NSTableColumn *)col row:(int)linha
{
    return [[itens objectAtIndex:linha] objectForKey:[col identifier]];
}

- (void)escolherPasta:(id)sender
{
    NSOpenPanel *op = [NSOpenPanel openPanel];
    [op setCanChooseFiles:NO];
    [op setCanChooseDirectories:YES];
    [op setAllowsMultipleSelection:NO];
    if ([op runModalForDirectory:pasta file:nil types:nil] == NSOKButton) {
        [self carregarPasta:[[op filenames] objectAtIndex:0]];
    }
}

- (void)verPassoAPasso:(id)sender
{
    NSString *html = [pasta stringByAppendingPathComponent:@"O_QUE_INSTALAR.html"];
    NSMutableString *txt;
    unsigned i;
    int n = 0;
    if ([[NSFileManager defaultManager] fileExistsAtPath:html]) {
        [[NSWorkspace sharedWorkspace] openFile:html];
        return;
    }
    txt = [NSMutableString string];
    for (i = 0; i < [itens count] && n < 40; i++) {
        NSDictionary *d = [itens objectAtIndex:i];
        n++;
        [txt appendFormat:@"%d. %@ (%@)\n", n, [d objectForKey:@"nome"], [d objectForKey:@"tipo"]];
    }
    NSRunAlertPanel(T("Ordem de instalação"), @"%@", @"OK", nil, nil,
                    [txt length] ? txt : T("A lista está vazia."));
}

- (void)ligarBotoes:(BOOL)sim
{
    [btnPasta setEnabled:sim];
    [btnGuia setEnabled:sim];
    [chkOpcionais setEnabled:sim];
    [btnInstalar setEnabled:sim];
}

- (void)instalar:(id)sender
{
    AuthorizationRef aut = NULL;
    AuthorizationItem direito;
    AuthorizationRights direitos;
    AuthorizationFlags opcoes;
    OSStatus st;
    FILE *saida = NULL;
    char *args[4];
    NSString *aviso;
    int resp;
    BOOL combo = NO;
    unsigned i;

    if (instalando || script == nil) return;
    direito.name = kAuthorizationRightExecute;
    direito.valueLength = 0;
    direito.value = NULL;
    direito.flags = 0;
    direitos.count = 1;
    direitos.items = &direito;
    opcoes = kAuthorizationFlagDefaults | kAuthorizationFlagInteractionAllowed |
             kAuthorizationFlagPreAuthorize | kAuthorizationFlagExtendRights;
    for (i = 0; i < [itens count]; i++) {
        NSDictionary *d = [itens objectAtIndex:i];
        if ([[d objectForKey:@"fase"] isEqualToString:@"combo"] &&
            ![[d objectForKey:@"situacao"] isEqualToString:T("Já instalado")]) combo = YES;
    }
    aviso = combo
        ? T("Primeiro vem o Combo. Depois dele o Mac precisa reiniciar 1 vez; aí você abre o "
            "Assistente de novo e ele instala o resto, sem reiniciar no meio.\n\n")
        : T("Os pacotes serão instalados em sequência, sem abrir o Instalador e sem reiniciar no "
            "meio.\n\n");
    aviso = [aviso stringByAppendingString:
        T("Você vai digitar a senha de administrador uma vez. Ao continuar, você aceita os "
          "contratos de licença da Apple de cada pacote. Feche os outros programas antes.")];
    resp = NSRunAlertPanel(T("Instalar agora?"), @"%@", T("Instalar"), @"Cancelar", nil, aviso);
    if (resp != NSAlertDefaultReturn) return;

    st = AuthorizationCreate(NULL, kAuthorizationEmptyEnvironment, kAuthorizationFlagDefaults, &aut);
    if (st == errAuthorizationSuccess) {
        st = AuthorizationCopyRights(aut, &direitos, NULL, opcoes, NULL);
    }
    if (st != errAuthorizationSuccess) {
        [lblStatus setStringValue:T("Instalação cancelada (sem a senha de administrador).")];
        if (aut) AuthorizationFree(aut, kAuthorizationFlagDefaults);
        return;
    }
    args[0] = (char *)[script fileSystemRepresentation];
    args[1] = "--automatico";
    args[2] = ([chkOpcionais state] == NSOnState) ? "--com-opcionais" : NULL;
    args[3] = NULL;
    st = AuthorizationExecuteWithPrivileges(aut, "/bin/sh", kAuthorizationFlagDefaults, args, &saida);
    AuthorizationFree(aut, kAuthorizationFlagDefaults);
    if (st != errAuthorizationSuccess || saida == NULL) {
        [lblStatus setStringValue:T("Não consegui iniciar a instalação.")];
        return;
    }
    instalando = YES;
    codigoFim = -1;
    [mensagemFim release];
    mensagemFim = nil;
    [self ligarBotoes:NO];
    [lblStatus setStringValue:T("Começando…")];
    [NSThread detachNewThreadSelector:@selector(lerSaida:) toTarget:self
                           withObject:[NSValue valueWithPointer:saida]];
}

/* Roda em outra linha de execucao: a janela nunca trava. */
- (void)lerSaida:(id)arg
{
    NSAutoreleasePool *pool = [[NSAutoreleasePool alloc] init];
    FILE *f = (FILE *)[arg pointerValue];
    char buf[4096];
    while (fgets(buf, sizeof(buf), f) != NULL) {
        NSString *l = textoDeDados([NSData dataWithBytes:buf length:strlen(buf)]);
        [self performSelectorOnMainThread:@selector(linhaRecebida:) withObject:l waitUntilDone:NO];
    }
    fclose(f);
    [self performSelectorOnMainThread:@selector(terminou:) withObject:nil waitUntilDone:NO];
    [pool release];
}

- (NSMutableDictionary *)itemComId:(NSString *)ident
{
    unsigned i;
    for (i = 0; i < [itens count]; i++) {
        NSMutableDictionary *d = [itens objectAtIndex:i];
        if ([[d objectForKey:@"id"] isEqualToString:ident]) return d;
    }
    return nil;
}

- (void)linhaRecebida:(NSString *)linha
{
    NSString *l = [linha stringByTrimmingCharactersInSet:[NSCharacterSet whitespaceAndNewlineCharacterSet]];
    NSArray *c = [l componentsSeparatedByString:@"\t"];
    NSString *tipo = [c count] ? [c objectAtIndex:0] : @"";
    if ([tipo isEqualToString:@"@@ITEM"] && [c count] >= 4) {
        int n = [[c objectAtIndex:1] intValue];
        int total = [[c objectAtIndex:2] intValue];
        unsigned i;
        [barra setMaxValue:(total > 0 ? total : 1)];
        [barra setDoubleValue:n - 1];
        [lblStatus setStringValue:[NSString stringWithFormat:T("Instalando %d de %d: %@"),
                                   n, total, [c objectAtIndex:3]]];
        for (i = 0; i < [itens count]; i++) {
            NSMutableDictionary *d = [itens objectAtIndex:i];
            if ([[d objectForKey:@"nome"] isEqualToString:[c objectAtIndex:3]] &&
                ![[d objectForKey:@"situacao"] isEqualToString:T("Já instalado")]) {
                [d setObject:T("Instalando…") forKey:@"situacao"];
                break;
            }
        }
    } else if ([tipo isEqualToString:@"@@OK"] && [c count] >= 2) {
        [[self itemComId:[c objectAtIndex:1]] setObject:T("Concluído") forKey:@"situacao"];
        [barra setDoubleValue:[barra doubleValue] + 1];
    } else if ([tipo isEqualToString:@"@@FALHOU"] && [c count] >= 2) {
        [[self itemComId:[c objectAtIndex:1]] setObject:T("Não instalou") forKey:@"situacao"];
    } else if ([tipo isEqualToString:@"@@FIM"] && [c count] >= 2) {
        codigoFim = [[c objectAtIndex:1] intValue];
        [mensagemFim release];
        mensagemFim = [([c count] >= 3 ? [c objectAtIndex:2] : @"") retain];
    } else if ([l length] > 0) {
        [lblDetalhe setStringValue:l];
    }
    [tabela reloadData];
}

- (void)reiniciar
{
    NSAppleScript *as = [[[NSAppleScript alloc] initWithSource:
                          @"tell application \"Finder\" to restart"] autorelease];
    [as executeAndReturnError:nil];
}

- (void)terminou:(id)nada
{
    NSString *msg = mensagemFim ? mensagemFim : @"";
    int resp;
    instalando = NO;
    [self ligarBotoes:YES];
    [self lerLista];
    if (codigoFim == 0 || codigoFim == 3) {
        NSString *texto = (codigoFim == 3)
            ? [NSString stringWithFormat:T("O sistema foi atualizado para o Mac OS X %@. Reinicie "
                                           "agora e, depois, abra o Assistente de novo para "
                                           "instalar o resto."), msg]
            : [NSString stringWithFormat:T("Instalação concluída: %@. Reinicie o Mac para "
                                           "terminar."), msg];
        [lblStatus setStringValue:(codigoFim == 3) ? T("Combo instalado: falta reiniciar.")
                                                   : T("Concluído.")];
        resp = NSRunAlertPanel(T("Pronto"), @"%@", T("Reiniciar Agora"), @"Depois", nil, texto);
        if (resp == NSAlertDefaultReturn) [self reiniciar];
    } else if (codigoFim == 2) {
        NSRunAlertPanel(T("Nada a fazer"), @"%@", @"OK", nil, nil,
                        T("Tudo desta lista já estava instalado."));
    } else if (codigoFim == 4) {
        NSRunAlertPanel(T("Falta o Combo"), @"%@", @"OK", nil, nil,
                        [NSString stringWithFormat:T("O Combo do Mac OS X %@ não está nesta pasta. "
                                                     "Baixe-o no Mac novo e tente de novo."), msg]);
    } else {
        [lblStatus setStringValue:T("A instalação parou.")];
        resp = NSRunAlertPanel(T("A instalação parou"), @"%@", @"OK", T("Abrir Registro"), nil,
            [NSString stringWithFormat:T("Parou em: %@.\n\nO motivo está no registro %@. Depois de "
                                         "resolver, clique em Instalar de novo: ele continua "
                                         "deste ponto."),
             [msg length] ? msg : T("(sem resposta do instalador)"), LOG_INSTALACAO]);
        if (resp == NSAlertAlternateReturn) {
            [[NSWorkspace sharedWorkspace] openFile:LOG_INSTALACAO withApplication:@"Console"];
        }
    }
}

@end

int main(int argc, const char *argv[])
{
    NSAutoreleasePool *pool = [[NSAutoreleasePool alloc] init];
    NSApplication *app = [NSApplication sharedApplication];
    Assistente *a = [[Assistente alloc] init];
    [app setDelegate:a];
    [app run];
    [pool release];
    return 0;
}
