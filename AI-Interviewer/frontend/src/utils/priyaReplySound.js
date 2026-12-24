export function primePriyaAudioContext(audioContextRef) {
  if (typeof window.AudioContext !== "function") return null;
  try {
    if (!audioContextRef.current || audioContextRef.current.state === "closed") {
      audioContextRef.current = new window.AudioContext();
    }
    if (audioContextRef.current.state === "suspended") {
      audioContextRef.current.resume().catch((error) => {
        console.warn("Priya's reply sound could not be enabled.", error);
      });
    }
    return audioContextRef.current;
  } catch (error) {
    console.warn("Priya's reply sound is unavailable.", error);
    return null;
  }
}

export function playPriyaReplySound(audioContext) {
  if (!audioContext || audioContext.state !== "running") return;
  const now = audioContext.currentTime;
  const oscillator = audioContext.createOscillator();
  const volume = audioContext.createGain();
  oscillator.type = "sine";
  oscillator.frequency.setValueAtTime(587.33, now);
  oscillator.frequency.setValueAtTime(739.99, now + 0.12);
  volume.gain.setValueAtTime(0.0001, now);
  volume.gain.exponentialRampToValueAtTime(0.025, now + 0.035);
  volume.gain.exponentialRampToValueAtTime(0.0001, now + 0.52);
  oscillator.connect(volume);
  volume.connect(audioContext.destination);
  oscillator.start(now);
  oscillator.stop(now + 0.54);
}
