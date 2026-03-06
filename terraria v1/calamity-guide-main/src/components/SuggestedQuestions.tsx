import { Sparkles } from "lucide-react";
import { SUGGESTED_QUESTIONS } from "@/lib/chat-types";
import oracleIcon from "@/assets/calamity-oracle-icon.png";

interface Props {
  onSelect: (q: string) => void;
}

export default function SuggestedQuestions({ onSelect }: Props) {
  return (
    <div className="flex-1 flex flex-col items-center justify-center px-4 py-12">
      <img src={oracleIcon} alt="" className="w-20 h-20 rounded-2xl mb-6 glow-primary" />
      <h2 className="text-2xl font-bold mb-2 glow-text">Calamity Oracle</h2>
      <p className="text-muted-foreground mb-8 text-center max-w-md">
        Your AI guide to the Terraria Calamity Mod. Ask about bosses, weapons, progression, and more.
      </p>
      <div className="grid grid-cols-1 sm:grid-cols-2 gap-2.5 w-full max-w-lg">
        {SUGGESTED_QUESTIONS.map(q => (
          <button
            key={q}
            onClick={() => onSelect(q)}
            className="glass-card rounded-xl px-4 py-3 text-left text-sm text-secondary-foreground hover:border-primary/40 hover:glow-primary transition-all flex items-start gap-2.5 group"
          >
            <Sparkles size={16} className="text-primary mt-0.5 shrink-0 group-hover:scale-110 transition-transform" />
            <span>{q}</span>
          </button>
        ))}
      </div>
    </div>
  );
}
