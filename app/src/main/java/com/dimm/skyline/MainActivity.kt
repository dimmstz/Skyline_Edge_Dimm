package com.dimm.skyline

import android.app.Activity
import android.os.Bundle
import android.widget.LinearLayout
import android.widget.ScrollView
import android.widget.TextView

class MainActivity : Activity() {
    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        val density = resources.displayMetrics.density
        fun dp(value: Int) = (value * density).toInt()
        val content = LinearLayout(this).apply {
            orientation = LinearLayout.VERTICAL
            setPadding(dp(24), dp(32), dp(24), dp(24))
            setBackgroundColor(0xFF101318.toInt())
        }
        fun addText(value: String, size: Float, color: Int, bold: Boolean = false) {
            content.addView(TextView(this).apply {
                text = value
                textSize = size
                setTextColor(color)
                if (bold) setTypeface(typeface, android.graphics.Typeface.BOLD)
                setPadding(0, dp(8), 0, dp(8))
            })
        }
        addText("SKYLINE DIMM", 26f, 0xFFFFFFFF.toInt(), true)
        addText("Reconstrução independente do Skyline Edge 69", 14f, 0xFFB8C1CC.toInt())
        addText("Status do projeto: integração nativa em andamento", 16f, 0xFF80CBC4.toInt(), true)
        addText(
            "Esta tela pertence ao aplicativo-base de diagnóstico; ela ainda não inicializa o núcleo do emulador. A presença de libskyline.so em um pacote separado não comprova a integração nem a execução de jogos.",
            14f, 0xFFE0E5EB.toInt()
        )
        addText("Próximos marcos", 18f, 0xFFFFFFFF.toInt(), true)
        addText(
            "1. Integrar a interface Kotlin à ponte JNI e ao núcleo C++/Vulkan.\n" +
                "2. Concluir a seleção de jogos e o acesso a arquivos via SAF.\n" +
                "3. Validar firmware, controles, áudio e reprodução de vídeo.\n" +
                "4. Testar inicialização e jogos no Galaxy M23.",
            14f, 0xFFB8C1CC.toInt()
        )
        setContentView(ScrollView(this).apply { addView(content) })
    }
}
