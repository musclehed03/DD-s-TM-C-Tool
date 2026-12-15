import { Play, Pause, Sparkles } from "lucide-react";
import { FaSpotify } from "react-icons/fa";

export function Player() {
  return (
    <div>
      <button title="Save to Your Library" aria-label="Play">
        <Play />
      </button>
      <span>{"Watch Later"}</span>
      <span>{"Deviant Mix - Tuned #1"}</span>
    </div>
  );
}
