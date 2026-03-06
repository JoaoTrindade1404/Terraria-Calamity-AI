import { useEffect, useRef, useState } from "react";
import ChatHeader from "@/components/ChatHeader";
import ChatMessage from "@/components/ChatMessage";
import ChatInput from "@/components/ChatInput";
import SuggestedQuestions from "@/components/SuggestedQuestions";
import LoadingDots from "@/components/LoadingDots";
import { useChat } from "@/hooks/use-chat";
import type { FontSize } from "@/lib/chat-types";

export default function Index() {
  const { messages, isLoading, sendMessage, clearChat, progression, setProgression, playerClass, setPlayerClass } = useChat();
  const [fontSize, setFontSize] = useState<FontSize>("md");
  const [highContrast, setHighContrast] = useState(false);
  const [installPrompt, setInstallPrompt] = useState<any>(null);
  const bottomRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [messages, isLoading]);

  useEffect(() => {
    const handler = (e: any) => { e.preventDefault(); setInstallPrompt(e); };
    window.addEventListener("beforeinstallprompt", handler);
    return () => window.removeEventListener("beforeinstallprompt", handler);
  }, []);

  const handleInstall = async () => {
    if (!installPrompt) return;
    installPrompt.prompt();
    setInstallPrompt(null);
  };

  return (
    <div className={`min-h-screen flex flex-col bg-background font-${fontSize} ${highContrast ? "high-contrast" : ""}`}>
      <ChatHeader
        onClear={clearChat}
        onNewChat={clearChat}
        progression={progression}
        onProgressionChange={setProgression}
        playerClass={playerClass}
        onClassChange={setPlayerClass}
        fontSize={fontSize}
        onFontSizeChange={setFontSize}
        highContrast={highContrast}
        onHighContrastToggle={() => setHighContrast(p => !p)}
        installPrompt={installPrompt}
        onInstall={handleInstall}
      />

      <main className="flex-1 flex flex-col max-w-[800px] w-full mx-auto">
        {messages.length === 0 ? (
          <SuggestedQuestions onSelect={sendMessage} />
        ) : (
          <div className="flex-1 overflow-y-auto px-4 py-6 space-y-4 scrollbar-thin">
            {messages.map(msg => (
              <ChatMessage key={msg.id} message={msg} />
            ))}
            {isLoading && <LoadingDots />}
            <div ref={bottomRef} />
          </div>
        )}
      </main>

      <div className="sticky bottom-0">
        <ChatInput onSend={sendMessage} disabled={isLoading} />
      </div>
    </div>
  );
}
