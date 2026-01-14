/**
 * Event Image Mapper Utility
 * Maps event names to corresponding images from the images folder
 */

// Import images
import birthdayImage from '../../images/birthday.jpg';
import concertImage from '../../images/concert.jpg';
import conferenceImage from '../../images/conference.jpg';
import festivalImage from '../../images/festival.jpg';
import sportsImage from '../../images/sports.jpg';
import weddingImage from '../../images/wedding.jpg';
import defaultImage from '../../images/default.jpg';

// Image mapping configuration
const imageMap: Record<string, string> = {
  birthday: birthdayImage,
  concert: concertImage,
  conference: conferenceImage,
  festival: festivalImage,
  sports: sportsImage,
  wedding: weddingImage,
};

// Keywords for each category
const categoryKeywords: Record<string, string[]> = {
  birthday: [
    'birthday', 'bday', 'b-day', 'birth day', 'anniversary', 'celebration',
    'party', 'turning', 'sweet sixteen', 'quinceañera', 'quinceañera'
  ],
  concert: [
    'concert', 'music', 'musical', 'performance', 'show', 'gig', 
    'band', 'singer', 'orchestra', 'symphony', 'recital', 'live music'
  ],
  conference: [
    'conference', 'summit', 'seminar', 'workshop', 'symposium', 'meeting',
    'convention', 'forum', 'congress', 'colloquium', 'roundtable', 'panel',
    'business', 'corporate', 'professional', 'training', 'presentation'
  ],
  festival: [
    'festival', 'fest', 'fair', 'carnival', 'fiesta', 'celebration',
    'cultural', 'food festival', 'music festival', 'art festival', 'expo',
    'exhibition', 'showcase', 'gathering', 'jamboree'
  ],
  sports: [
    'sports', 'sport', 'game', 'match', 'tournament', 'championship',
    'competition', 'athletic', 'football', 'basketball', 'baseball', 
    'soccer', 'tennis', 'golf', 'hockey', 'volleyball', 'watch party',
    'super bowl', 'world cup', 'playoff', 'finals', 'race', 'marathon',
    'triathlon', 'olympics', 'league', 'esports', 'gaming', 'twitch'
  ],
  wedding: [
    'wedding', 'marriage', 'nuptials', 'matrimony', 'ceremony',
    'reception', 'bridal', 'bride', 'groom', 'engagement', 'rehearsal dinner',
    'vows', 'exchange', 'union'
  ],
};

/**
 * Get the appropriate image for an event based on its name
 * @param eventName - The name of the event
 * @returns The image URL/path for the event
 */
export function getEventImage(eventName: string): string {
  if (!eventName) {
    // Default fallback - return default image
    return defaultImage;
  }

  const normalizedName = eventName.toLowerCase().trim();

  // Check each category for keyword matches
  for (const [category, keywords] of Object.entries(categoryKeywords)) {
    for (const keyword of keywords) {
      if (normalizedName.includes(keyword)) {
        return imageMap[category];
      }
    }
  }

  // Default fallback if no match found
  return defaultImage;
}

/**
 * Get all available event images
 * @returns Object with all image mappings
 */
export function getAllEventImages(): Record<string, string> {
  return { ...imageMap };
}

/**
 * Get image category for an event name
 * @param eventName - The name of the event
 * @returns The category name or 'default'
 */
export function getEventImageCategory(eventName: string): string {
  if (!eventName) {
    return 'default';
  }

  const normalizedName = eventName.toLowerCase().trim();

  for (const [category, keywords] of Object.entries(categoryKeywords)) {
    for (const keyword of keywords) {
      if (normalizedName.includes(keyword)) {
        return category;
      }
    }
  }

  return 'default';
}
