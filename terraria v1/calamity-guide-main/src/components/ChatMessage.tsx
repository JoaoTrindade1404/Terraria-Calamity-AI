import { Copy, Check } from "lucide-react";
import { useState } from "react";
import ReactMarkdown from "react-markdown";
import remarkGfm from "remark-gfm";
import type { ChatMessage as Msg } from "@/lib/chat-types";

export default function ChatMessage({ message }: { message: Msg }) {
  const [copied, setCopied] = useState(false);
  const isAi = message.role === "assistant";

  const handleCopy = () => {
    navigator.clipboard.writeText(message.content);
    setCopied(true);
    setTimeout(() => setCopied(false), 2000);
  };

  return (
    <div className={`flex ${isAi ? "justify-start" : "justify-end"} group`}>
      <div className={`relative max-w-[85%] rounded-2xl px-4 py-3 ${
        isAi
          ? "bg-calamity-ai ai-bubble-glow border border-border"
          : "bg-calamity-user border border-border"
      }`}>
        {isAi ? (
          <div className="markdown-content">
            <ReactMarkdown remarkPlugins={[remarkGfm]}>
              {message.content}
            </ReactMarkdown>
          </div>
        ) : (
          <p className="whitespace-pre-wrap">{message.content}</p>
        )}

        {isAi && (
          <button
            onClick={handleCopy}
            className="absolute -bottom-3 right-2 opacity-0 group-hover:opacity-100 transition-opacity bg-secondary rounded-md p-1 border border-border"
            title="Copy message"
            aria-label="Copy message"
          >
            {copied ? <Check size={14} className="text-primary" /> : <Copy size={14} className="text-muted-foreground" />}
          </button>
        )}
      </div>
    </div>
  );
}
