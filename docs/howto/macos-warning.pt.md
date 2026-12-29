---
source_sha: "91e0fa67de40"
---

# Por que o macOS mostra um aviso { #why-macos-shows-a-warning }

As versões do AgenticOS para Mac são assinadas com o certificado Developer ID Application da VSTORM SP Z O O e notarizadas pela Apple. Um DMG baixado da [página de versões](https://github.com/vstorm-co/agenticos/releases/latest) abre sem o diálogo **Apple could not verify this app**. Abrir o aplicativo não concede a ele acesso à tela nem ao microfone.

## Se o aviso ainda aparecer { #if-the-warning-still-appears }

Versões até 1.117.0 usavam um certificado autoassinado e não eram notarizadas. Se você estiver instalando uma delas, mova o aplicativo para Applications, tente abri-lo uma vez e depois use **System Settings → Privacy & Security → Open Anyway** se sua organização permitir isso. Siga as [instruções da Apple](https://support.apple.com/en-us/102445). Não desabilite o Gatekeeper globalmente.

Uma versão atual que ainda mostra o aviso não foi baixada do projeto ou foi alterada após a assinatura. Exclua-a e baixe-a novamente da página de versões.

## Instalar pela linha de comando { #install-from-the-command-line }

`brew install --cask vstorm-co/agenticos/agenticos` e o [instalador do projeto](https://github.com/vstorm-co/agenticos/blob/main/scripts/install_macos.sh) instalam a versão para o seu Mac. O script verifica o checksum da versão e a impressão digital confirmada do editor. Ele para diante de uma resposta de pin ausente ou malformada, uma divergência de assinatura ou um checksum que falhou. Antes de publicar o checksum do Homebrew, o fluxo de trabalho de release monta ambas as imagens Mac e verifica cada aplicativo contra a impressão digital confirmada do editor. Um pin ausente, assinatura inválida ou assinante diferente para a publicação.

## Manter permissões entre atualizações { #keep-permissions-across-updates }

As permissões de Screen Recording e Microphone estão vinculadas à identidade de assinatura do aplicativo. A primeira atualização de uma versão autoassinada para uma notarizada muda essa identidade, então o macOS pede essas permissões mais uma vez. Versões posteriores mantêm o mesmo certificado e as concessões com ele. Habilite apenas as permissões de que você precisa na configuração do aplicativo ou nas configurações do macOS.

## Configurar a assinatura de release { #configure-release-signing }

Mantenedores armazenam o certificado Developer ID como P12 em base64 em `APPLE_CERTIFICATE`, com `APPLE_CERTIFICATE_PASSWORD`, `APPLE_SIGNING_IDENTITY`, `APPLE_TEAM_ID`, `APPLE_ID` e uma `APPLE_PASSWORD` específica do aplicativo como segredos em `apps-release`, e definem a variável de repositório `AGENTICOS_MACOS_SIGNING_ENABLED=true`. Confirme apenas a impressão digital pública SHA-1 do certificado em `scripts/macos_signing_identity.txt`, nunca o P12 nem sua senha. A [configuração de release desktop](../desktop.md#installers-and-updates) lista todos os segredos.

Com a variável desligada, as versões fazem fallback para o certificado autoassinado estável feito por `scripts/create_macos_signing_cert.sh`. Essas versões não são notarizadas, e o pin deve indicar esse certificado em vez disso.
