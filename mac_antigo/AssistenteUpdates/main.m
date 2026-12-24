/*
 * Assistente de Updates - janela nativa para o Mac antigo (Mac OS X 10.2 a 10.5, PowerPC).
 *
 * A janela so mostra e acompanha. Quem decide a ordem e instala e o INSTALAR_<versao>.command
 * que o app do projeto (no Mac novo) grava junto com os updates, a partir dos proprios pacotes,
 * ou, sem ele, a lista pronta LISTA_<versao>.sh que vai dentro do Assistente (mesmo script, que
 * aceita qualquer pasta com --pasta=... e baixa da Apple os essenciais que faltam):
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
#include <unistd.h>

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
    BOOL pronta;            /* script = a lista que vem dentro do Assistente */
    NSString *mensagemFim;
    BOOL instalando;
    int codigoFim;
}
- (void)carregarPasta:(NSString *)dir;
- (BOOL)usarListaProntaEm:(NSString *)dir;
- (void)usarScript:(NSString *)arq pasta:(NSString *)dir;
- (void)explicarFalta;
- (NSString *)opcaoPasta;
- (void)lerLista;
- (void)escolherPasta:(id)sender;
- (void)verPassoAPasso:(id)sender;
- (void)instalar:(id)sender;
@end

/* ---------------------------------------------------------------- busca do instalador
 * O Assistente precisa do INSTALAR_<versao>_....command que o app do Mac novo grava junto com
 * os updates. A pessoa pode escolher a pasta certa, uma subpasta dela, a pasta de cima (ex.: a
 * Mesa) ou o proprio arquivo: a busca acha nos quatro casos. Funcoes C simples, sem estado, para
 * o teste automatico (main --procurar) rodar exatamente o mesmo codigo da janela. */
enum { SIT_ACHOU = 0, SIT_OUTRA_VERSAO = 1, SIT_CODIGO = 2, SIT_NADA = 3 };
#define LIMITE_PASTAS 300

static BOOL ehInstaladorDaVersao(NSString *nome, NSString *versao)
{
    NSString *com_ = [NSString stringWithFormat:@"INSTALAR_%@_", versao];
    NSString *exato = [NSString stringWithFormat:@"INSTALAR_%@.command", versao];
    return [nome hasSuffix:@".command"] && ([nome hasPrefix:com_] || [nome isEqualToString:exato]);
}

/* O INSTALAR_ que esta direto em dir (o primeiro em ordem alfabetica), ou nil. */
static NSString *instaladorEm(NSString *dir, NSString *versao, BOOL qualquerVersao)
{
    NSArray *nomes = [[[NSFileManager defaultManager] directoryContentsAtPath:dir]
                      sortedArrayUsingSelector:@selector(compare:)];
    unsigned i;
    for (i = 0; i < [nomes count]; i++) {
        NSString *nome = [nomes objectAtIndex:i];
        BOOL serve = qualquerVersao
            ? ([nome hasPrefix:@"INSTALAR_"] && [nome hasSuffix:@".command"])
            : ehInstaladorDaVersao(nome, versao);
        if (serve) return [dir stringByAppendingPathComponent:nome];
    }
    return nil;
}

/* Pastas que nao vale abrir na busca: ocultas, programas e pacotes. */
static BOOL pastaComum(NSString *nome)
{
    NSString *ext = [[nome pathExtension] lowercaseString];
    if ([nome hasPrefix:@"."]) return NO;
    if ([ext isEqualToString:@"app"] || [ext isEqualToString:@"pkg"] ||
        [ext isEqualToString:@"mpkg"] || [ext isEqualToString:@"lproj"] ||
        [ext isEqualToString:@"framework"] || [ext isEqualToString:@"bundle"]) return NO;
    return YES;
}

/* Procura na pasta, em ate 2 niveis de subpastas e em ate 2 pastas acima. */
static NSString *procurarInstalador(NSString *dir, NSString *versao, BOOL qualquerVersao)
{
    NSFileManager *fm = [NSFileManager defaultManager];
    NSMutableArray *nivel = [NSMutableArray arrayWithObject:dir];
    NSMutableArray *proximo;
    NSString *achado;
    NSString *acima;
    unsigned i, j;
    int profundidade;
    int vistas = 0;

    for (profundidade = 0; profundidade <= 2; profundidade++) {
        proximo = [NSMutableArray array];
        for (i = 0; i < [nivel count]; i++) {
            NSString *d = [nivel objectAtIndex:i];
            NSArray *nomes;
            achado = instaladorEm(d, versao, qualquerVersao);
            if (achado != nil) return achado;
            if (profundidade == 2) continue;
            nomes = [[fm directoryContentsAtPath:d] sortedArrayUsingSelector:@selector(compare:)];
            for (j = 0; j < [nomes count] && vistas < LIMITE_PASTAS; j++) {
                NSString *nome = [nomes objectAtIndex:j];
                NSString *sub = [d stringByAppendingPathComponent:nome];
                BOOL ehDir = NO;
                if (pastaComum(nome) && [fm fileExistsAtPath:sub isDirectory:&ehDir] && ehDir) {
                    [proximo addObject:sub];
                    vistas++;
                }
            }
        }
        nivel = proximo;
    }
    acima = dir;
    for (i = 0; i < 2; i++) {
        NSString *pai = [acima stringByDeletingLastPathComponent];
        if ([pai length] <= 1 || [pai isEqualToString:acima]) break;
        achado = instaladorEm(pai, versao, qualquerVersao);
        if (achado != nil) return achado;
        acima = pai;
    }
    return nil;
}

/* A pasta do codigo do Assistente (a mac_antigo do ZIP do GitHub, ou a do main.m)? */
static BOOL pastaDoCodigo(NSString *dir)
{
    NSFileManager *fm = [NSFileManager defaultManager];
    return ([fm fileExistsAtPath:[dir stringByAppendingPathComponent:@"main.m"]] &&
            [fm fileExistsAtPath:[dir stringByAppendingPathComponent:@"Info.plist"]]) ||
           [fm fileExistsAtPath:[dir stringByAppendingPathComponent:@"AssistenteUpdates/main.m"]];
}

/* O que a pessoa escolheu (pasta ou arquivo) -> o INSTALAR_ desta versao, ou nil.
 * Em *situacao, SIT_ACHOU ou por que nao achou; em *pastaUsada, a pasta a mostrar; em *outro,
 * o INSTALAR_ de outra versao, se houver. */
static NSString *resolverEscolha(NSString *caminho, NSString *versao, int *situacao,
                                 NSString **pastaUsada, NSString **outro)
{
    NSFileManager *fm = [NSFileManager defaultManager];
    NSString *dir = caminho;
    NSString *achado;
    BOOL ehDir = NO;

    *outro = nil;
    if ([fm fileExistsAtPath:caminho isDirectory:&ehDir] && !ehDir) {
        if (ehInstaladorDaVersao([caminho lastPathComponent], versao)) {
            *situacao = SIT_ACHOU;
            *pastaUsada = [caminho stringByDeletingLastPathComponent];
            return caminho;
        }
        dir = [caminho stringByDeletingLastPathComponent];
    }
    achado = procurarInstalador(dir, versao, NO);
    if (achado != nil) {
        *situacao = SIT_ACHOU;
        *pastaUsada = [achado stringByDeletingLastPathComponent];
        return achado;
    }
    *pastaUsada = dir;
    *outro = procurarInstalador(dir, versao, YES);
    if (*outro != nil) *situacao = SIT_OUTRA_VERSAO;
    else if (pastaDoCodigo(dir)) *situacao = SIT_CODIGO;
    else *situacao = SIT_NADA;
    return nil;
}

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
        T("Escolha a pasta onde estão os seus updates. Se faltar um essencial, ele é baixado "
          "da Apple."))];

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

    /* Pasta inicial: a do proprio Assistente, se tiver o INSTALAR_; senao, a ultima usada. */
    inicial = [[[NSBundle mainBundle] bundlePath] stringByDeletingLastPathComponent];
    [self carregarPasta:inicial];
    if (script == nil || pronta) {
        NSString *ultima = [[NSUserDefaults standardUserDefaults] stringForKey:@"pastaEscolhida"];
        BOOL ehDir = NO;
        if (ultima != nil && [[NSFileManager defaultManager] fileExistsAtPath:ultima
                                                                  isDirectory:&ehDir] && ehDir) {
            [self carregarPasta:ultima];
        }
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

/* Pasta ou arquivo escolhido: acha o INSTALAR_ desta versao (ali, nas subpastas ou acima). */
- (void)carregarPasta:(NSString *)caminho
{
    int situacao = SIT_NADA;
    NSString *usada = nil;
    NSString *outro = nil;
    NSString *achado = resolverEscolha(caminho, versaoCurta, &situacao, &usada, &outro);

    if (achado != nil) {
        pronta = NO;
        [self usarScript:achado pasta:usada];
        return;
    }
    if ([self usarListaProntaEm:usada]) return;
    [usada retain];
    [pasta release];
    pasta = usada;
    [script release];
    script = nil;
    [campoPasta setStringValue:usada];
    [itens removeAllObjects];
    [versaoFinal release];
    versaoFinal = nil;
    [modo release];
    modo = nil;
    if (situacao == SIT_OUTRA_VERSAO) {
        [lblStatus setStringValue:[NSString stringWithFormat:
            T("Aqui só tem o instalador de outra versão: %@"), [outro lastPathComponent]]];
        [lblDetalhe setStringValue:[NSString stringWithFormat:
            T("Este Mac é o %@. No Mac novo, clique em Ver o Que Instalar com os updates do %@."),
            versaoOS, versaoCurta]];
    } else if (situacao == SIT_CODIGO) {
        [lblStatus setStringValue:T("Esta é a pasta do código do Assistente, não a dos updates.")];
        [lblDetalhe setStringValue:T("Escolha a pasta Mac_OS_X_PPC_Updates, que o app do Mac novo "
                                     "prepara em Ver o Que Instalar.")];
    } else {
        [lblStatus setStringValue:[NSString stringWithFormat:
            T("Não achei o INSTALAR_%@_….command nesta pasta nem perto dela."), versaoCurta]];
        [lblDetalhe setStringValue:T("No Mac novo: baixe os updates, clique em Ver o Que Instalar "
                                     "e traga a pasta Mac_OS_X_PPC_Updates inteira.")];
    }
    [btnInstalar setEnabled:NO];
    [tabela reloadData];
}

/* Sem o INSTALAR_ do Mac novo: a lista desta versao que vem dentro do Assistente, se houver. */
- (BOOL)usarListaProntaEm:(NSString *)dir
{
    NSString *lista = [[NSBundle mainBundle] pathForResource:
                       [NSString stringWithFormat:@"LISTA_%@", versaoCurta] ofType:@"sh"];
    if (lista == nil) return NO;
    pronta = YES;
    [self usarScript:lista pasta:dir];
    return YES;
}

- (void)usarScript:(NSString *)arq pasta:(NSString *)dir
{
    [dir retain];
    [pasta release];
    pasta = dir;
    [arq retain];
    [script release];
    script = arq;
    [campoPasta setStringValue:dir];
    [itens removeAllObjects];
    [versaoFinal release];
    versaoFinal = nil;
    [modo release];
    modo = nil;
    [self lerLista];
}

/* Depois de Escolher Pasta sem achar o instalador: os 3 passos, numa janela. */
- (void)explicarFalta
{
    NSString *texto = [NSString stringWithFormat:
        T("O Assistente precisa do INSTALAR_%@_….command, que o app do Mac novo cria:\n\n"
          "1. No Mac novo, baixe os updates do Mac OS X %@ e clique em Ver o Que Instalar.\n"
          "2. Traga a pasta Mac_OS_X_PPC_Updates inteira para este Mac (pendrive, disco ou "
          "Compartilhar na Rede).\n"
          "3. Aqui, clique em Escolher Pasta e escolha essa pasta (ou o próprio "
          "INSTALAR_….command)."), versaoCurta, versaoCurta];
    NSRunAlertPanel(T("Falta o instalador desta versão"), @"%@", @"OK", nil, nil, texto);
}

- (void)lerLista
{
    NSTask *t = [[[NSTask alloc] init] autorelease];
    NSPipe *p = [NSPipe pipe];
    NSArray *linhas;
    NSString *texto;
    unsigned i;
    int pendentes = 0;
    int baixar = 0;
    int naPasta = 0;
    double bytes = 0;
    BOOL errada = NO;

    [itens removeAllObjects];
    [t setLaunchPath:@"/bin/sh"];
    [t setArguments:[NSArray arrayWithObjects:script, @"--lista", [self opcaoPasta], nil]];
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
            } else if (!achado && [c count] >= 9 &&
                       [(NSString *)[c objectAtIndex:8] length] > 0) {
                double b = [[c objectAtIndex:8] doubleValue];
                situacao = [NSString stringWithFormat:T("Vai baixar da Apple (%.0f MB)"), b / 1e6];
                bytes += b;
                baixar++;
                pendentes++;
            } else if (!achado) {
                situacao = T("Falta nesta pasta");
                pendentes++;
            } else {
                situacao = T("Pronto para instalar");
                pendentes++;
            }
            if (achado) naPasta++;
            [d setObject:situacao forKey:@"situacao"];
            [itens addObject:d];
        }
    }
    [tabela reloadData];
    [barra setDoubleValue:0];
    if (pronta) {
        [lblDetalhe setStringValue:[NSString stringWithFormat:
            T("Reconheci %d update(s) do Mac OS X %@ nesta pasta."), naPasta, versaoCurta]];
    } else {
        [lblDetalhe setStringValue:[NSString stringWithFormat:T("Instalador: %@"),
                                    [script lastPathComponent]]];
    }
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
        [lblStatus setStringValue:(baixar > 0)
            ? [NSString stringWithFormat:T("%d pacote(s) para instalar; %d a baixar (%.0f MB)."),
               pendentes, baixar, bytes / 1e6]
            : [NSString stringWithFormat:T("%d pacote(s) para instalar."), pendentes]];
        [btnInstalar setEnabled:YES];
    }
}

/* A pasta dos updates, para o script (so a lista pronta precisa: o INSTALAR_ usa a dele). */
- (NSString *)opcaoPasta
{
    return pronta ? [@"--pasta=" stringByAppendingString:pasta] : nil;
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
    [op setCanChooseFiles:YES];        /* a pasta dos updates ou o proprio INSTALAR_....command */
    [op setCanChooseDirectories:YES];
    [op setAllowsMultipleSelection:NO];
    if ([op runModalForDirectory:pasta file:nil types:nil] == NSOKButton) {
        [self carregarPasta:[[op filenames] objectAtIndex:0]];
        [[NSUserDefaults standardUserDefaults] setObject:pasta forKey:@"pastaEscolhida"];
        if (script == nil) [self explicarFalta];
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
    char *args[7];
    int n = 0;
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
    if (pronta) {
        aviso = [aviso stringByAppendingString:
            T("Os essenciais que faltam são baixados da Apple antes: deixe este Mac na "
              "internet.\n\n")];
    }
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
    /* Passa pelo proprio Assistente (--como-root): so ele troca o usuario real para root. O
     * /bin/sh chamado direto pode abrir mao da permissao, que vem so no usuario efetivo. */
    args[n++] = "--como-root";
    args[n++] = (char *)[script fileSystemRepresentation];
    args[n++] = "--automatico";
    if ([chkOpcionais state] == NSOnState) args[n++] = "--com-opcionais";
    if (pronta) args[n++] = (char *)[[self opcaoPasta] fileSystemRepresentation];
    args[n] = NULL;
    st = AuthorizationExecuteWithPrivileges(aut,
        [[[NSBundle mainBundle] executablePath] fileSystemRepresentation],
        kAuthorizationFlagDefaults, args, &saida);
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
    } else if ([tipo isEqualToString:@"@@BAIXANDO"] && [c count] >= 4) {
        [barra setDoubleValue:0];
        [lblStatus setStringValue:[NSString stringWithFormat:T("Baixando %@ de %@: %@"),
                                   [c objectAtIndex:1], [c objectAtIndex:2], [c objectAtIndex:3]]];
    } else if ([tipo isEqualToString:@"@@PROGRESSO"] && [c count] >= 3) {
        double total = [[c objectAtIndex:2] doubleValue];
        double feito = [[c objectAtIndex:1] doubleValue];
        [barra setMaxValue:(total > 0 ? total : 1)];
        [barra setDoubleValue:feito];
        [lblDetalhe setStringValue:[NSString stringWithFormat:T("%.1f de %.1f MB"),
                                    feito / 1e6, total / 1e6]];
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
    } else if (codigoFim == 5) {
        [lblStatus setStringValue:T("O download parou. Nada foi instalado.")];
        NSRunAlertPanel(T("Não consegui baixar"), @"%@", @"OK", nil, nil,
            [NSString stringWithFormat:T("Parou em: %@.\n\nConfira se este Mac está na internet, se "
                                         "há espaço no disco e se dá para gravar na pasta "
                                         "escolhida. Depois clique em Instalar de novo: ele "
                                         "continua de onde parou."), msg]);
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
    NSApplication *app;
    Assistente *a;

    /* So para o teste automatico: AssistenteUpdates --procurar <pasta ou arquivo> <versao>
     * mostra o que a janela faria com essa escolha (ACHEI/OUTRA/CODIGO/NADA), sem abri-la. */
    if (argc == 4 && strcmp(argv[1], "--procurar") == 0) {
        int situacao = SIT_NADA;
        NSString *usada = nil;
        NSString *outro = nil;
        NSString *achado = resolverEscolha([NSString stringWithUTF8String:argv[2]],
                                           [NSString stringWithUTF8String:argv[3]],
                                           &situacao, &usada, &outro);
        if (situacao == SIT_ACHOU) printf("ACHEI %s\n", [achado fileSystemRepresentation]);
        else if (situacao == SIT_OUTRA_VERSAO) printf("OUTRA %s\n", [outro fileSystemRepresentation]);
        else if (situacao == SIT_CODIGO) printf("CODIGO\n");
        else printf("NADA\n");
        [pool release];
        return 0;
    }
    /* Chamado por instalar: com a permissao que a senha deu (AuthorizationExecuteWithPrivileges).
     * Sem essa permissao, o setuid falha e nada roda. */
    if (argc >= 3 && strcmp(argv[1], "--como-root") == 0) {
        char *novo[8];
        int i;
        int n = 0;
        novo[n++] = "/bin/sh";
        for (i = 2; i < argc && n < 7; i++) novo[n++] = (char *)argv[i];
        novo[n] = NULL;
        [pool release];
        if (geteuid() != 0 || setuid(0) != 0) {
            printf("@@FIM\t1\tsem a permissao de administrador\n");
            return 1;
        }
        execv("/bin/sh", novo);
        return 1;
    }
    app = [NSApplication sharedApplication];
    a = [[Assistente alloc] init];
    [app setDelegate:a];
    [app run];
    [pool release];
    return 0;
}
