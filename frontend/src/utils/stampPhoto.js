// Geo-tagging helpers for the crop-damage evidence pack.

const MAX_SIDE = 1600;

/** Current position, or null if the farmer denies access or it times out. */
export function getPosition(timeoutMs = 10000) {
  return new Promise((resolve) => {
    if (!navigator.geolocation) return resolve(null);
    navigator.geolocation.getCurrentPosition(
      (pos) =>
        resolve({
          latitude: pos.coords.latitude,
          longitude: pos.coords.longitude,
          accuracy: pos.coords.accuracy,
        }),
      () => resolve(null),
      { enableHighAccuracy: true, timeout: timeoutMs, maximumAge: 60000 }
    );
  });
}

/** "YYYY-MM-DDTHH:MM:SS" in the phone's local time (what the farmer sees). */
export function localIsoDateTime(d = new Date()) {
  const pad = (n) => String(n).padStart(2, "0");
  return `${d.getFullYear()}-${pad(d.getMonth() + 1)}-${pad(d.getDate())}T${pad(d.getHours())}:${pad(d.getMinutes())}:${pad(d.getSeconds())}`;
}

/**
 * Resize the photo and burn the date, time and GPS position into a band at
 * the bottom, so the evidence stays readable even if the file is shared on
 * its own. Returns a JPEG Blob.
 */
export async function stampPhoto(file, takenAt, position) {
  const bitmap = await createImageBitmap(file);
  const scale = Math.min(1, MAX_SIDE / Math.max(bitmap.width, bitmap.height));
  const width = Math.round(bitmap.width * scale);
  const height = Math.round(bitmap.height * scale);

  const canvas = document.createElement("canvas");
  canvas.width = width;
  canvas.height = height;
  const ctx = canvas.getContext("2d");
  ctx.drawImage(bitmap, 0, 0, width, height);
  bitmap.close();

  const band = Math.max(56, Math.round(height * 0.09));
  ctx.fillStyle = "rgba(0, 0, 0, 0.62)";
  ctx.fillRect(0, height - band, width, band);

  const fontSize = Math.round(band * 0.3);
  ctx.fillStyle = "#FFFFFF";
  ctx.font = `600 ${fontSize}px sans-serif`;
  ctx.textBaseline = "middle";

  const pad = Math.round(fontSize * 0.7);
  const line1 = takenAt.toLocaleString("en-IN", {
    day: "2-digit",
    month: "short",
    year: "numeric",
    hour: "2-digit",
    minute: "2-digit",
  });
  const line2 = position
    ? `GPS ${position.latitude.toFixed(5)}, ${position.longitude.toFixed(5)}  (±${Math.round(position.accuracy)} m)`
    : "GPS: not available";

  ctx.fillText(line1, pad, height - band + band * 0.32);
  ctx.fillText(line2, pad, height - band + band * 0.7);

  ctx.textAlign = "right";
  ctx.font = `700 ${fontSize}px sans-serif`;
  ctx.fillText("CottonKavach", width - pad, height - band + band * 0.32);

  return new Promise((resolve) => canvas.toBlob(resolve, "image/jpeg", 0.85));
}

/** Scale a photo down to MAX_SIDE as JPEG, for quick uploads on slow networks. */
export async function shrinkPhoto(file) {
  const bitmap = await createImageBitmap(file);
  const scale = Math.min(1, MAX_SIDE / Math.max(bitmap.width, bitmap.height));
  const canvas = document.createElement("canvas");
  canvas.width = Math.round(bitmap.width * scale);
  canvas.height = Math.round(bitmap.height * scale);
  canvas.getContext("2d").drawImage(bitmap, 0, 0, canvas.width, canvas.height);
  return new Promise((resolve) => canvas.toBlob(resolve, "image/jpeg", 0.85));
}
