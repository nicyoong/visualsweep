import type { DuplicateGroup, ImageRecord } from "@/types";

function image(
  id: string,
  name: string,
  folder: string,
  width: number,
  height: number,
  sizeBytes: number,
  tone: string,
  takenAt: string,
): ImageRecord {
  return { id, name, path: `${folder}/${name}`, width, height, sizeBytes, tone, takenAt };
}

export const mockGroups: DuplicateGroup[] = [
  {
    id: "group-1",
    kind: "exact",
    score: 1,
    savingsBytes: 8_460_000,
    images: [
      image("i1", "IMG_2041.jpg", "C:/Users/Admin/Pictures/iCloud", 4032, 3024, 4_230_000, "ocean", "2026-08-14T17:22:00Z"),
      image("i2", "IMG_2041 copy.jpg", "C:/Users/Admin/Downloads", 4032, 3024, 4_230_000, "ocean", "2026-08-14T17:22:00Z"),
      image("i3", "IMG_2041 (1).jpg", "D:/Backup/Photos", 4032, 3024, 4_230_000, "ocean", "2026-08-14T17:22:00Z"),
    ],
  },
  {
    id: "group-2",
    kind: "similar",
    score: 0.92,
    savingsBytes: 5_180_000,
    images: [
      image("i4", "coast-evening.jpg", "C:/Users/Admin/Pictures/Trips", 6000, 4000, 3_140_000, "sunset", "2026-07-02T19:04:00Z"),
      image("i5", "coast-evening-edited.jpg", "C:/Users/Admin/Pictures/Edits", 5472, 3648, 2_720_000, "sunset", "2026-07-02T19:06:00Z"),
      image("i6", "coast-evening-small.jpg", "C:/Users/Admin/Desktop", 3000, 2000, 1_020_000, "sunset", "2026-07-03T08:11:00Z"),
    ],
  },
  {
    id: "group-3",
    kind: "exact",
    score: 1,
    savingsBytes: 720_000,
    images: [
      image("i7", "Screen Shot 2026-09-08.png", "C:/Users/Admin/Desktop", 2880, 1800, 720_000, "dusk", "2026-09-08T11:30:00Z"),
      image("i8", "Screen Shot 2026-09-08 copy.png", "C:/Users/Admin/Downloads", 2880, 1800, 720_000, "dusk", "2026-09-08T11:30:00Z"),
    ],
  },
];
