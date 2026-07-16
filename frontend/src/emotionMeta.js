export const EMOTION_META = {
  neutral: { label: "Steady", color: "var(--primary)", soft: "var(--primary-soft)" },
  anxious: { label: "Anxious", color: "var(--gold)", soft: "var(--gold-soft)" },
  stressed: { label: "Stressed", color: "var(--gold)", soft: "var(--gold-soft)" },
  sad: { label: "Low", color: "var(--blue)", soft: "var(--blue-soft)" },
  tired: { label: "Tired", color: "var(--lavender)", soft: "var(--lavender-soft)" },
  hopeful: { label: "Hopeful", color: "var(--leaf)", soft: "var(--leaf-soft)" },
  angry: { label: "Frustrated", color: "var(--brick)", soft: "var(--brick-soft)" },
  crisis: { label: "In crisis", color: "var(--brick)", soft: "var(--brick-soft)" },
};

export function metaFor(emotion) {
  return EMOTION_META[emotion] || EMOTION_META.neutral;
}
