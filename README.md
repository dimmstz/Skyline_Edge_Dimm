<div align="center">

<img src="assets/skyline-dimm-icon.svg" alt="Ícone principal do Skyline Dimm" width="160" height="160" />

# Skyline Dimm

**Reconstrução independente do Skyline Edge para Android**

[![Skyline Dimm - CI, Native Build and Release](https://github.com/dimmstz/Skyline_Edge_Dimm/actions/workflows/android-build.yml/badge.svg?branch=master)](https://github.com/dimmstz/Skyline_Edge_Dimm/actions/workflows/android-build.yml)
[![Latest Release](https://img.shields.io/github/v/release/dimmstz/Skyline_Edge_Dimm?display_name=tag)](https://github.com/dimmstz/Skyline_Edge_Dimm/releases)

</div>

> **Estado do projeto:** o repositório mantém uma aplicação Android de diagnóstico e um fluxo separado que compila a fonte nativa Strato/Skyline para ARM64. A presença de `libskyline.so` no APK nativo não comprova, por si só, que o scaffold da raiz esteja integrado ao núcleo ou que jogos já funcionem. A execução real ainda depende de validação em dispositivo.

## Versão configurada

| Campo | Valor |
|---|---|
| Versão Android | `0.1.219` |
| versionCode | `76` |
| Tag correspondente | `v0.1.219` |
| Application ID | `com.dimm.skyline` |
| ABI nativa | `arm64-v8a` |
| minSdk / targetSdk | `29 / 35` |
| JDK / Gradle | `17 / 8.9` |

A fonte única da versão é [`version.properties`](version.properties). Para cada publicação, atualize em conjunto `VERSION_NAME`, `VERSION_CODE` e `RELEASE_TAG`. O código da versão deve sempre aumentar; a tag deve ser exatamente `v${VERSION_NAME}`. O workflow valida esses contratos e não reutiliza uma tag já publicada para uma nova versão.

## Compilações e artefatos

O workflow [Android CI and Release](.github/workflows/android-build.yml) executa:

- Em todo push de branch: testes, build Android, validação dos pacotes e build nativa ARM64.
- Em pull requests: testes e verificações de build, sem acesso a segredos de assinatura nem publicação.
- Manualmente: em **Actions → Android CI and Release → Run workflow**; a opção `build_reference_core` permite solicitar explicitamente a compilação nativa longa.
- Em push para `master`: publicação versionada somente do APK nativo ARM64, após assinatura persistente e validação estrutural.

### Artefatos

| Artefato | Conteúdo | Uso |
|---|---|---|
| `SkylineDimm-Scaffold-Android-<run>` | APK debug, APK/AAB do scaffold, metadados e SHA-256 | Diagnóstico da camada Android |
| `Skyline-Dimm-Advanced-Graphics-Video-APK` | APK nativo ARM64, metadados, informações de build e SHA-256 | Teste do pacote nativo compilado |

**Atenção:** o APK de release do artefato `SkylineDimm-Scaffold-Android-<run>` é o scaffold da raiz, não o emulador nativo. Para obter o APK nativo, use o artefato `Skyline-Dimm-Advanced-Graphics-Video-APK` da mesma execução.

A CI verifica identidade do pacote, versão, ABI, integridade ZIP, alinhamento, assinatura e arquitetura ELF da biblioteca nativa no APK correspondente. Isso comprova a integridade estrutural da compilação, não a compatibilidade de jogos ou FPS em aparelho.

## Tags e GitHub Releases

A Release oficial contém **somente o APK nativo ARM64**: `SkylineDimm-M23-ARM64.apk`. O APK/AAB pequeno da camada scaffold é mantido apenas como artefato de diagnóstico do Actions e nunca será anexado à Release para não ser confundido com o emulador.

O job de publicação só roda após a compilação nativa e as validações completas. Antes de criar a tag, ele confirma:

- Package `com.dimm.skyline`, versão e versionCode correspondentes a `version.properties`.
- ABI `arm64-v8a`, biblioteca `lib/arm64-v8a/libskyline.so` e arquitetura ELF64/AArch64.
- Integridade ZIP, alinhamento, assinatura persistente e SHA-256.
- Tamanho mínimo de 10 MiB, para bloquear o APK scaffold ou um pacote nativo incompleto.

O job recusa tags já existentes. Para uma nova publicação, incremente `VERSION_NAME` e `VERSION_CODE` e defina `RELEASE_TAG=v<VERSION_NAME>`. Não há duas tarefas concorrentes tentando criar a mesma Release. Pull requests e branches de desenvolvimento compilam e testam, mas não publicam.

### Assinatura persistente

Configure em **Settings → Secrets and variables → Actions**:

- `ANDROID_KEYSTORE_BASE64`
- `ANDROID_STORE_PASSWORD`
- `ANDROID_KEY_ALIAS`
- `ANDROID_KEY_PASSWORD`

Sem os quatro segredos válidos, o workflow pode produzir APKs de teste assinados temporariamente, mas não deve publicar esses pacotes como atualização distribuível. Uma assinatura temporária não atualiza instalações assinadas com outra chave.

Nunca armazene keystore, senhas, firmware, `prod.keys` ou `title.keys` no repositório, nos logs ou nos artefatos.

## Ambiente e compilação local

Requisitos: JDK 17, Android SDK Platform 35, Build Tools 35.0.0 e Gradle 8.9.

```bash
gradle --no-daemon clean testDebugUnitTest assembleDebug assembleRelease bundleRelease
```

Saídas do scaffold:

- `app/build/outputs/apk/debug/app-debug.apk`
- `app/build/outputs/apk/release/`
- `app/build/outputs/bundle/release/app-release.aab`

## Auditorias e documentação

- [Análise estrutural do APK](APK_REVERSE_ENGINEERING.md)
- [Mapeamento DEX/JNI/ELF](docs/EDGE69_REVERSE_ENGINEERING.md)
- [Correlação com fonte pública](docs/EDGE69_SOURCE_CORRELATION.md)
- [Auditoria de recursos VFX/FPS](docs/VFX_FPS_BACKEND_AUDIT.md)
- [Compatibilidade e desempenho Adreno 619](docs/PERFORMANCE_ADRENO_619.md)
- [Histórico de alterações](CHANGELOG.md)

## Próximas etapas técnicas

1. Integrar o núcleo nativo ao aplicativo Android por Kotlin/JNI/C++/Vulkan.
2. Implementar seleção e execução de jogos com SAF/URI.
3. Integrar firmware e configurações de forma segura, sem incluir chaves privadas.
4. Validar controles, áudio, vídeo e renderização.
5. Medir FPS, frametime, memória e temperatura em dispositivos reais, incluindo Galaxy M23/Adreno 619 e GPUs Mali.
6. Declarar compatibilidade funcional somente após testes práticos reproduzíveis.

## Licenças e atribuições

O projeto reúne componentes com licenças distintas. Preserve os avisos de copyright e os arquivos de licença de cada dependência. Skyline Dimm é um projeto independente, sem afiliação ou endosso dos autores originais do Skyline ou de fabricantes de dispositivos.
