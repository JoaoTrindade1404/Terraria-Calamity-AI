import { Trash2, Plus, Download, Type, Eye } from "lucide-react";
import oracleIcon from "@/assets/calamity-oracle-icon.png";
import { PROGRESSION_STAGES, PLAYER_CLASSES } from "@/lib/chat-types";
import type { ProgressionStage, PlayerClass, FontSize } from "@/lib/chat-types";

interface Props {
  onClear: () => void;
  onNewChat: () => void;
  progression: ProgressionStage;
  onProgressionChange: (v: ProgressionStage) => void;
  playerClass: PlayerClass;
  onClassChange: (v: PlayerClass) => void;
  fontSize: FontSize;
  onFontSizeChange: (v: FontSize) => void;
  highContrast: boolean;
  onHighContrastToggle: () => void;
  installPrompt: any;
  onInstall: () => void;
}

export default function ChatHeader({
  onClear, onNewChat, progression, onProgressionChange,
  playerClass, onClassChange, fontSize, onFontSizeChange,
  highContrast, onHighContrastToggle, installPrompt, onInstall
}: Props) {
  return (
    <header className="glass-card sticky top-0 z-50 border-b border-border">
      <div className="max-w-[800px] mx-auto px-4 py-3">
        {/* Top row */}
        <div className="flex items-center justify-between gap-3">
          <div className="flex items-center gap-2.5">
            <img src={oracleIcon} alt="Calamity Oracle" className="w-9 h-9 rounded-lg" />
            <h1 className="text-xl font-bold glow-text bg-clip-text">
              Calamity Oracle
            </h1>
          </div>
          <div className="flex items-center gap-1.5">
            {installPrompt && (
              <button onClick={onInstall} className="p-2 rounded-lg hover:bg-secondary transition-colors text-muted-foreground hover:text-foreground" title="Install App" aria-label="Install App">
                <Download size={18} />
              </button>
            )}
            <button onClick={onHighContrastToggle} className={`p-2 rounded-lg transition-colors ${highContrast ? 'bg-primary/20 text-primary' : 'hover:bg-secondary text-muted-foreground hover:text-foreground'}`} title="Toggle high contrast" aria-label="Toggle high contrast">
              <Eye size={18} />
            </button>
            <div className="flex items-center rounded-lg border border-border overflow-hidden">
              {(["sm", "md", "lg"] as FontSize[]).map(s => (
                <button key={s} onClick={() => onFontSizeChange(s)} className={`px-2 py-1.5 text-xs font-medium transition-colors ${fontSize === s ? 'bg-primary/20 text-primary' : 'text-muted-foreground hover:text-foreground'}`} aria-label={`Font size ${s}`}>
                  <Type size={s === "sm" ? 12 : s === "md" ? 15 : 18} />
                </button>
              ))}
            </div>
            <button onClick={onNewChat} className="p-2 rounded-lg hover:bg-secondary transition-colors text-muted-foreground hover:text-foreground" title="New Chat" aria-label="New Chat">
              <Plus size={18} />
            </button>
            <button onClick={onClear} className="p-2 rounded-lg hover:bg-destructive/20 transition-colors text-muted-foreground hover:text-destructive" title="Clear Chat" aria-label="Clear Chat">
              <Trash2 size={18} />
            </button>
          </div>
        </div>
        {/* Bottom row: selectors */}
        <div className="flex items-center gap-2 mt-2 flex-wrap">
          <select
            value={progression}
            onChange={e => onProgressionChange(e.target.value as ProgressionStage)}
            className="bg-secondary text-secondary-foreground rounded-lg px-2.5 py-1.5 text-xs font-medium border border-border focus:outline-none focus:ring-1 focus:ring-ring"
            aria-label="Game progression stage"
          >
            {PROGRESSION_STAGES.map(s => <option key={s} value={s}>{s}</option>)}
          </select>
          <div className="flex items-center gap-0.5 rounded-lg border border-border overflow-hidden">
            {PLAYER_CLASSES.map(c => (
              <button
                key={c}
                onClick={() => onClassChange(c)}
                className={`px-2.5 py-1.5 text-xs font-medium transition-colors ${playerClass === c ? 'bg-primary/20 text-primary' : 'text-muted-foreground hover:text-foreground hover:bg-secondary'}`}
                aria-label={`Select ${c} class`}
              >
                {c}
              </button>
            ))}
          </div>
        </div>
      </div>
    </header>
  );
}
