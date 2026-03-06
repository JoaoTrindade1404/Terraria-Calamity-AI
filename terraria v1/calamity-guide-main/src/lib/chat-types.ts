export interface ChatMessage {
  id: string;
  role: "user" | "assistant";
  content: string;
  timestamp: number;
}

export type FontSize = "sm" | "md" | "lg";
export type ProgressionStage = "Pre-Boss" | "Pre-Hardmode" | "Hardmode" | "Post-Moon Lord" | "Post-Yharon" | "Endgame";
export type PlayerClass = "Melee" | "Ranged" | "Mage" | "Summoner" | "Rogue";

export const PROGRESSION_STAGES: ProgressionStage[] = [
  "Pre-Boss", "Pre-Hardmode", "Hardmode", "Post-Moon Lord", "Post-Yharon", "Endgame"
];

export const PLAYER_CLASSES: PlayerClass[] = [
  "Melee", "Ranged", "Mage", "Summoner", "Rogue"
];

export const SUGGESTED_QUESTIONS = [
  "Best melee weapon pre-Moon Lord?",
  "Calamity boss progression",
  "Murasama vs Exoblade DPS",
  "How to beat Supreme Calamitas?",
  "Best Rogue weapons for Hardmode?",
  "What accessories for Mage endgame?",
];
