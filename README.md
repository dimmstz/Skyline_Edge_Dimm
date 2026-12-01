# Skyline Dimm

[![Android CI and Release](https://github.com/dimmstz/Skyline_Edge_Dimm/actions/workflows/android-build.yml/badge.svg?branch=master)](https://github.com/dimmstz/Skyline_Edge_Dimm/actions/workflows/android-build.yml)
[![Latest Release](https://img.shields.io/github/v/release/dimmstz/Skyline_Edge_Dimm?display_name=tag)](https://github.com/dimmstz/Skyline_Edge_Dimm/releases)

Projeto independente de reconstrução e estudo do Skyline Edge 69 para Android. O repositório contém uma base Android mínima, ferramentas de análise do APK, patches para uma fonte pública Strato/Skyline e automação de compilação.

> **Estado atual:** o aplicativo Android da raiz ainda é um scaffold de diagnóstico. A build nativa Strato/Skyline é produzida separadamente; a presença de `libskyline.so` nesse APK não significa que o scaffold já esteja integrado ao núcleo. Ainda não é uma versão final funcional do emulador.

## Estado técnico

- Identidade Android do projeto: `com.dimm.skyline`.
- SDK de compilação/alvo: API 35.
- JDK: 17; Gradle do CI: 8.9.
- A fonte nativa de referência é fixada no workflow por commit, para tornar as builds reproduzíveis.
- A integração JNI, a interface de emulação e a execução de jogos precisam ser concluídas e validadas em aparelho.
- Os testes automatizados de vídeo/Vulkan não substituem testes visuais e de desempenho no Galaxy M23.

Consulte:
- [Análise estrutural do APK](APK_REVERSE_ENGINEERING.md)
- [Mapeamento DEX/JNI/ELF](docs/EDGE69_REVERSE_ENGINEERING.md)
- [Correlação com fonte pública](docs/EDGE69_SOURCE_CORRELATION.md)
- [Auditoria de recursos VFX/FPS](docs/VFX_FPS_BACKEND_AUDIT.md)
- [Compatibilidade e desempenho Adreno 619](docs/PERFORMANCE_ADRENO_619.md)

## GitHub Actions

Workflow principal: [`.github/workflows/android-build.yml`](.github/workflows/android-build.yml).

### Quando executa

- Push para qualquer branch.
- Pull request para qualquer branch.
- Execução manual em **Actions → Android CI and Release → Run workflow**.

A CI padrão compila o scaffold Android e executa os testes unitários. Ela não publica Releases em branches de desenvolvimento nem em pull requests.

### Artefatos da CI

O artefato `SkylineDimm-Android-<run number>` pode conter:

| Arquivo | Descrição |
|---|---|
| `SkylineDimm-debug.apk` | APK de depuração para testes locais. |
| `SkylineDimm-release.apk` | Variante release do scaffold; pode estar sem assinatura persistente. |
| `SkylineDimm-release.aab` | Android App Bundle do scaffold; não representa ainda o emulador integrado. |
| `DEBUG-METADATA.txt` / `RELEASE-METADATA.txt` | Identidade e versão extraídas dos pacotes. |
| `SHA256SUMS.txt` | Hashes SHA-256 dos artefatos. |
| `SIGNING_STATUS.txt` | Situação da assinatura. |

Os artefatos temporários expiram conforme a retenção configurada no workflow.

### Build nativa Strato/Skyline

A compilação nativa de referência é longa e fica separada da CI rápida do scaffold.

Para executá-la manualmente:
1. Abra **Actions → Android CI and Release → Run workflow**.
2. Selecione a branch de desenvolvimento desejada.
3. Marque `build_reference_core`.
4. Execute o workflow.

O job baixa a revisão fixa da fonte de referência, aplica os patches Dimm, executa verificações automatizadas e tenta compilar o APK ARM64. O artefato chama-se `Skyline-Dimm-Advanced-Graphics-Video-APK`.

A compilação nativa automática em push fica restrita à branch principal `master`. Em branches de desenvolvimento, use o disparo manual para evitar builds nativas longas em cada commit.

### Publicação de Releases

A publicação automática é restrita a builds na `master` e exige assinatura persistente configurada. A CI de PR e de branches de desenvolvimento não recebe permissão para publicar releases.

Antes de uma nova publicação, atualize em conjunto os três valores em `version.properties`:

- `VERSION_NAME`: versão Android.
- `VERSION_CODE`: inteiro positivo, sempre crescente.
- `RELEASE_TAG`: deve ser exatamente `v${VERSION_NAME}`.

O workflow recusa publicar se a tag já existir. Isso evita mover ou sobrescrever acidentalmente uma versão publicada.

Configure os seguintes GitHub Actions Secrets em **Settings → Secrets and variables → Actions** para assinatura persistente:

- `ANDROID_KEYSTORE_BASE64`
- `ANDROID_STORE_PASSWORD`
- `ANDROID_KEY_ALIAS`
- `ANDROID_KEY_PASSWORD`

Nunca adicione keystore, senhas, firmware, prod.keys ou title.keys ao repositório, logs ou artefatos. Builds assinadas com chave temporária são apenas para teste e não podem atualizar instalações assinadas com outra chave.

## Compilar localmente

Requisitos: JDK 17, Android SDK com plataforma 35 e Build Tools 35.0.0, Gradle 8.9.

Na raiz do repositório:

```bash
gradle --no-daemon clean testDebugUnitTest assembleDebug assembleRelease bundleRelease
```

Saídas:
- `app/build/outputs/apk/debug/app-debug.apk`
- `app/build/outputs/apk/release/`
- `app/build/outputs/bundle/release/app-release.aab`

## Estrutura principal

```text
.
├── .github/workflows/
│   ├── android-build.yml
│   └── cleanup-actions.yml
├── app/
│   ├── build.gradle.kts
│   └── src/main/
├── docs/
├── tests/
├── third_party/
├── tools/
├── version.properties
├── APK_ANALYSIS.json
└── README.md
```

## Próximas etapas

1. Integrar o núcleo nativo ao aplicativo Android (Kotlin/JNI/C++/Vulkan).
2. Implementar seleção e execução de jogos com acesso SAF/URI sem cópias desnecessárias.
3. Integrar firmware e configurações de forma segura, sem armazenar ou publicar chaves privadas.
4. Validar decodificação de vídeo, controles, áudio e renderização.
5. Medir FPS, frametime, memória e temperatura no Galaxy M23 e em GPUs Mali.
6. Só então declarar uma versão funcional e promover os artefatos para distribuição.

## Licenças e atribuições

O repositório inclui componentes e patches com licenças distintas. Preserve os avisos de copyright e os arquivos de licença de cada dependência. A presença de uma licença em um componente não concede automaticamente direitos sobre o APK de referência ou sobre bibliotecas de terceiros.

Skyline Dimm é um projeto independente, sem afiliação ou endosso dos autores originais do Skyline ou de fabricantes de dispositivos.
