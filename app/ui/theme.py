import gradio as gr


SYSTEM_FONTS = [
    "ui-sans-serif",
    "system-ui",
    "-apple-system",
    "Segoe UI",
    "Roboto",
    "Helvetica Neue",
    "Arial",
    "sans-serif"
]

MONO_FONTS = [
    "ui-monospace",
    "SFMono-Regular",
    "Consolas",
    "Menlo",
    "monospace"
]

THEME = gr.themes.Base(
    primary_hue="blue",
    neutral_hue="slate",
    font=SYSTEM_FONTS,
    font_mono=MONO_FONTS
).set(
    body_background_fill_dark="#0b1120",
    body_text_color_dark="#e2e8f0",
    body_text_color_subdued_dark="#94a3b8",
    background_fill_primary_dark="#0f172a",
    background_fill_secondary_dark="#111c33",
    block_background_fill_dark="#0f172a",
    block_border_color_dark="#1e293b",
    border_color_primary_dark="#1e293b",
    border_color_accent_dark="#3b82f6",
    input_background_fill_dark="#111c33",
    input_border_color_dark="#1e293b",
    input_border_color_focus_dark="#3b82f6",
    button_primary_background_fill_dark="#2563eb",
    button_primary_background_fill_hover_dark="#3b82f6",
    button_primary_text_color_dark="#ffffff",
    button_secondary_background_fill_dark="#1e293b",
    button_secondary_background_fill_hover_dark="#273449",
    button_secondary_text_color_dark="#e2e8f0",
    color_accent_soft_dark="#1e3a8a",
    link_text_color_dark="#60a5fa",
    link_text_color_hover_dark="#93c5fd"
)


FORCE_DARK_JS = """
() => {
    document.documentElement.classList.add("dark");
    document.body.classList.add("dark");

    function attachChatScroll() {
        const chat = document.querySelector(
            '#portfolio-chat [role="log"]'
        );

        if (!chat) return false;

        const messageCount = () => {
            const messages = chat.querySelector(".message-wrap");
            return messages ? messages.children.length : 0;
        };

        let previousCount = messageCount();

        const observer = new MutationObserver(() => {
            const currentCount = messageCount();

            if (currentCount > previousCount) {
                requestAnimationFrame(() => {
                    chat.scrollTop = chat.scrollHeight;
                });
            }

            previousCount = currentCount;
        });

        observer.observe(chat, {
            childList: true,
            subtree: true
        });

        return true;
    }

    if (!attachChatScroll()) {
        const setupObserver = new MutationObserver(() => {
            if (attachChatScroll()) {
                setupObserver.disconnect();
            }
        });

        setupObserver.observe(document.body, {
            childList: true,
            subtree: true
        });
    }
}
"""

CSS = """
.gradio-container {
    max-width: 860px !important;
    margin: 0 auto !important;
}

.message {
    padding: 12px 16px !important;
    border-radius: 14px !important;
    line-height: 1.55;
}

textarea {
    border-radius: 12px !important;
}

textarea:focus {
    border-color: #3b82f6 !important;
    box-shadow: 0 0 0 3px rgba(59, 130, 246, 0.25) !important;
}

@media (max-width: 640px) {
    .gradio-container {
        padding: 0 8px !important;
    }

    .message {
        padding: 10px 12px !important;
    }
}


/* Hide all chatbot scrollbars without disabling scrolling. */
#portfolio-chat,
#portfolio-chat * {
    scrollbar-width: none !important;
    -ms-overflow-style: none !important;
}

/* Chrome, Edge, and Safari */
#portfolio-chat::-webkit-scrollbar,
#portfolio-chat *::-webkit-scrollbar {
    display: none !important;
    width: 0 !important;
    height: 0 !important;
}
"""
