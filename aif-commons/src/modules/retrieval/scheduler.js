// AIF Commons — Spaced Repetition Scheduler
// SM-2 inspired, simplified for weekly book club cadence.
// Intervals: R1=1d, R2=7d, R3=21d, R4=45d

const INTERVALS_DAYS = { R1: 1, R2: 7, R3: 21, R4: 45 };

export function getNextReviewType(reviews) {
  const completed = (reviews || []).filter(r => r.done).map(r => r.type);
  const sequence = ['R1', 'R2', 'R3', 'R4'];
  return sequence.find(r => !completed.includes(r)) || null;
}

export function getDueDate(completedAt, reviewType, avgScore = null) {
  let days = INTERVALS_DAYS[reviewType] || 7;

  // Adaptive: if previous avg score was low, shorten interval
  if (avgScore !== null) {
    if (avgScore < 0.4) days = Math.ceil(days * 0.5);
    else if (avgScore > 0.8) days = Math.ceil(days * 1.3);
  }

  const d = new Date(completedAt);
  d.setDate(d.getDate() + days);
  return d.toISOString().split('T')[0];
}

export function isDue(queueItem) {
  const next = getNextReviewType(queueItem.reviews);
  if (!next) return false;
  const review = (queueItem.reviews || []).find(r => r.type === next && !r.done);
  if (!review) return false;
  return review.due <= new Date().toISOString().split('T')[0];
}

export function createQueueEntry(bookSlug, chapterIndex, concepts) {
  const completedAt = new Date().toISOString();
  const r1Due = getDueDate(completedAt, 'R1');
  const r2Due = getDueDate(completedAt, 'R2');
  const r3Due = getDueDate(completedAt, 'R3');
  const r4Due = getDueDate(completedAt, 'R4');

  return {
    id: `${bookSlug}-ch${chapterIndex}-${Date.now()}`,
    book: bookSlug,
    chapter: chapterIndex,
    concepts,
    completedAt,
    reviews: [
      { type: 'R1', due: r1Due, done: false },
      { type: 'R2', due: r2Due, done: false },
      { type: 'R3', due: r3Due, done: false },
      { type: 'R4', due: r4Due, done: false },
    ],
  };
}

export function markReviewDone(queueItem, reviewType, score) {
  const review = (queueItem.reviews || []).find(r => r.type === reviewType);
  if (review) { review.done = true; review.score = score; review.completedAt = new Date().toISOString(); }
}

export function formatDueDate(dateStr) {
  const today = new Date().toISOString().split('T')[0];
  const tomorrow = new Date(Date.now() + 86400000).toISOString().split('T')[0];
  if (dateStr === today) return 'Due today';
  if (dateStr === tomorrow) return 'Due tomorrow';
  const days = Math.round((new Date(dateStr) - new Date(today)) / 86400000);
  if (days < 0) return `${Math.abs(days)}d overdue`;
  return `Due in ${days}d`;
}
