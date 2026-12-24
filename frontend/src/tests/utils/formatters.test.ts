import { describe, it, expect } from "vitest";
import { formatDuration, formatFileSize } from "@/utils/formatters";

describe("formatters", () => {
  it("formats duration seconds to mm:ss", () => {
    expect(formatDuration(125)).toBe("2:05");
    expect(formatDuration(0)).toBe("0:00");
  });

  it("formats bytes to human-readable sizes", () => {
    expect(formatFileSize(1024)).toBe("1.0 KB");
    expect(formatFileSize(5242880)).toBe("5.0 MB");
  });
});
