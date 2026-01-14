/**
 * Tests for Event Image Mapper
 * Run with: npm test eventImageMapper.test.ts
 */

import { describe, it, expect } from 'vitest';
import { getEventImage, getEventImageCategory } from '../utils/eventImageMapper';

describe('Event Image Mapper', () => {
  describe('getEventImage', () => {
    it('should return sports image for birthday events', () => {
      const testCases = [
        'Birthday Party',
        'John\'s Birthday Celebration',
        'Sweet Sixteen Party',
        'My 30th Birthday Bash'
      ];
      
      testCases.forEach(eventName => {
        const image = getEventImage(eventName);
        expect(image).toContain('birthday');
      });
    });

    it('should return sports image for sports events', () => {
      const testCases = [
        'Sports Watch Party',
        'Super Bowl Party',
        'Basketball Game',
        'Football Match',
        'Tennis Tournament'
      ];
      
      testCases.forEach(eventName => {
        const image = getEventImage(eventName);
        expect(image).toContain('sports');
      });
    });

    it('should return sports image for music events', () => {
      const testCases = [
        'Rock Concert',
        'Music Performance',
        'Symphony Orchestra Night',
        'Live Music Show',
        'Band Gig'
      ];
      
      testCases.forEach(eventName => {
        const image = getEventImage(eventName);
        expect(image).toContain('concert');
      });
    });

    it('should return sports image for business events', () => {
      const testCases = [
        'Tech Conference 2025',
        'Business Summit',
        'Annual Meeting',
        'Corporate Workshop',
        'Professional Development Seminar'
      ];
      
      testCases.forEach(eventName => {
        const image = getEventImage(eventName);
        expect(image).toContain('conference');
      });
    });

    it('should return sports image for festival events', () => {
      const testCases = [
        'Music Festival',
        'Food Festival',
        'Cultural Festival',
        'Art Fair',
        'Community Carnival'
      ];
      
      testCases.forEach(eventName => {
        const image = getEventImage(eventName);
        expect(image).toContain('festival');
      });
    });

    it('should return sports image for wedding events', () => {
      const testCases = [
        'Sarah and John\'s Wedding',
        'Wedding Ceremony',
        'Marriage Celebration',
        'Wedding Reception',
        'Bridal Shower'
      ];
      
      testCases.forEach(eventName => {
        const image = getEventImage(eventName);
        expect(image).toContain('wedding');
      });
    });

    it('should return sports image for unmatched events', () => {
      const testCases = [
        'Random Event',
        'Unknown Gathering',
        'Miscellaneous Meeting'
      ];
      
      testCases.forEach(eventName => {
        const image = getEventImage(eventName);
        expect(image).toContain('default');
      });
    });

    it('should handle empty or null event names gracefully', () => {
      expect(getEventImage('')).toContain('default');
      expect(getEventImage(null as any)).toContain('default');
      expect(getEventImage(undefined as any)).toContain('default');
    });

    it('should be case-insensitive', () => {
      expect(getEventImage('BIRTHDAY PARTY')).toContain('birthday');
      expect(getEventImage('birthday party')).toContain('birthday');
      expect(getEventImage('BiRtHdAy PaRtY')).toContain('birthday');
    });
  });

  describe('getEventImageCategory', () => {
    it('should return correct categories', () => {
      expect(getEventImageCategory('Birthday Party')).toBe('birthday');
      expect(getEventImageCategory('Sports Watch Party')).toBe('sports');
      expect(getEventImageCategory('Tech Conference')).toBe('conference');
      expect(getEventImageCategory('Music Festival')).toBe('festival');
      expect(getEventImageCategory('Wedding Ceremony')).toBe('wedding');
      expect(getEventImageCategory('Rock Concert')).toBe('concert');
    });

    it('should return default category for unmatched events', () => {
      expect(getEventImageCategory('Unknown Event')).toBe('default');
      expect(getEventImageCategory('')).toBe('default');
    });
  });
});
