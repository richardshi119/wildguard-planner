export function positionForCell(row: number, column: number, rows: number, columns: number) {
  return { top: (row / rows) * 100, left: (column / columns) * 100 };
}

export function riskColor(input: number) {
  const risk = Math.max(0, Math.min(1, input));
  return `hsl(${46 - risk * 40} 78% ${66 - risk * 28}%)`;
}
