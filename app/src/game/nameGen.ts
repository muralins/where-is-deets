// Fun, kid-friendly Costa Rica explorer handle generator.

const PREFIX = [
  'Captain', 'Misty', 'Jungle', 'Canopy', 'Sunny', 'Lucky', 'Speedy', 'Emerald',
  'Happy', 'Wild', 'Volcano', 'Cloud', 'Swift', 'Magic', 'Brave', 'Golden',
  'Sneaky', 'Tropical', 'Bouncy', 'Super', 'Turbo', 'River',
];

const CREATURE = [
  'Toucan', 'Sloth', 'Jaguar', 'Quetzal', 'Monkey', 'Frog', 'Morpho', 'Macaw',
  'Tapir', 'Coati', 'Iguana', 'Orchid', 'Fern', 'Puma', 'Waterfall',
];

const PERSONA = [
  'Scout', 'Explorer', 'Tracker', 'Ranger', 'Seeker', 'Guide', 'Hero', 'Star',
  'Legend', 'Dash', 'Finder', 'Adventurer', 'Ninja', 'Champion', 'Spy',
];

const SPECIAL = [
  'Arenal Scout', 'La Fortuna Fox', 'Monteverde Mist', 'Captain Quetzal',
  'Turbo Toucan', 'Super Sloth', 'Pura Vida Kid', 'Canopy Kid',
  'Volcano Tracker', 'Cloud Forest Spy', 'Jungle Jumper', 'Deets Detective',
];

function pick<T>(arr: T[]): T {
  return arr[Math.floor(Math.random() * arr.length)];
}

export function randomTacoName(): string {
  const roll = Math.random();
  if (roll < 0.22) return pick(SPECIAL);
  if (roll < 0.62) {
    const p = pick(PREFIX);
    const f = pick(CREATURE);
    return `${p} ${f}`;
  }
  return `${pick(CREATURE)} ${pick(PERSONA)}`;
}
