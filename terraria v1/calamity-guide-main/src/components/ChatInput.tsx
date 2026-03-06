import { Send } from "lucide-react";
import { useState, useRef, type KeyboardEvent } from "react";

interface Props {
  onSend: (msg: string) => void;
  disabled: boolean;
}

export default function ChatInput({ onSend, disabled }: Props) {
  const [value, setValue] = useState("");
  const textareaRef = useRef<HTMLTextAreaElement>(null);

  const handleSend = () => {
    const trimmed = value.trim();
    if (!trimmed || disabled) return;
    onSend(trimmed);
    setValue("");
    if (textareaRef.current) textareaRef.current.style.height = "auto";
  };

  const handleKeyDown = (e: KeyboardEvent) => {
    if (e.key === "Enter" && !e.shiftKey) {
      e.preventDefault();
      handleSend();
    }
  };

  const handleInput = () => {
    const el = textareaRef.current;
    if (el) {
      el.style.height = "auto";
      el.style.height = Math.min(el.scrollHeight, 150) + "px";
    }
  };

  return (
    <div className="glass-card border-t border-border p-4">
      <div className="max-w-[800px] mx-auto flex items-end gap-3">
        <textarea
          ref={textareaRef}
          value={value}
          onChange={e => { setValue(e.target.value); handleInput(); }}
          onKeyDown={handleKeyDown}
          placeholder="Ask the Oracle about Calamity..."
          rows={1}
          disabled={disabled}
          className="flex-1 bg-secondary rounded-xl px-4 py-3 resize-none text-foreground placeholder:text-muted-foreground focus:outline-none focus:ring-2 focus:ring-ring border border-border scrollbar-thin"
          aria-label="Message input"
        />
        <button
          onClick={handleSend}
          disabled={disabled || !value.trim()}
          className="gradient-primary p-3 rounded-xl transition-all hover:scale-105 disabled:opacity-40 disabled:hover:scale-100 glow-primary"
          aria-label="Send message"
        >
          <Send size={20} className="text-primary-foreground" />
        </button>
      </div>
    </div>
  );
}
