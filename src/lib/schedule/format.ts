// Newer ICU versions put a narrow no-break space before AM/PM; normalise all whitespace to plain spaces.
const plainSpaces = (text: string) => text.replace(/\s/g, ' ');

export function formatTime(date: Date): string {
	return plainSpaces(date.toLocaleTimeString('en-US', { hour: 'numeric', minute: '2-digit' }));
}

export function formatTimeRange(start: Date, end: Date): string {
	return `${formatTime(start)} – ${formatTime(end)}`;
}

export function formatDayHeading(day: Date): string {
	return day.toLocaleDateString('en-US', { weekday: 'long', month: 'long', day: 'numeric' });
}
