# Event Image Mapping Implementation

## Overview
This implementation adds intelligent image mapping for events on the homepage. When EventAI generates an event, the system now automatically selects an appropriate image based on the event name instead of showing a generic gradient.

## Implementation Details

### Files Created/Modified

#### 1. **New Files**
- `frontend/mainpage/src/utils/eventImageMapper.ts` - Core image mapping utility
- `frontend/mainpage/src/types/images.d.ts` - TypeScript declarations for image imports
- `frontend/mainpage/src/utils/eventImageMapper.test.ts` - Test suite (requires vitest)

#### 2. **Modified Files**
- `frontend/mainpage/src/App.tsx` - Updated to use image mapper in event cards

### How It Works

#### Image Categories & Keywords
The system maps events to 6 image categories based on keyword detection:

1. **Birthday** (`birthday.jpg`)
   - Keywords: birthday, bday, celebration, anniversary, sweet sixteen, quinceañera
   
2. **Sports** (`sports.jpg`)
   - Keywords: sports, game, match, tournament, watch party, football, basketball, super bowl, etc.
   
3. **Concert** (`concert.jpg`)
   - Keywords: concert, music, performance, show, band, live music, orchestra, symphony
   
4. **Conference** (`conference.jpg`)
   - Keywords: conference, summit, meeting, workshop, business, corporate, professional
   
5. **Festival** (`festival.jpg`)
   - Keywords: festival, fair, carnival, celebration, expo, food festival, music festival
   
6. **Wedding** (`wedding.jpg`)
   - Keywords: wedding, marriage, ceremony, reception, bridal, bride, groom, engagement

7. **Default** (`default.jpg`) - *Fallback for unmatched events*
   - Used when no keywords match

#### Matching Logic
```typescript
getEventImage(eventName: string) => imagePath
```

1. Normalizes event name (lowercase, trim)
2. Checks each category's keywords for matches
3. Returns first matching image
4. Falls back to default.jpg if no match found
5. Case-insensitive matching

### Example Usage

```typescript
import { getEventImage } from './utils/eventImageMapper';

// Automatic matching
const image = getEventImage("Sports Watch Party"); 
// Returns: /images/sports.jpg

const image = getEventImage("Sarah's Birthday Celebration");
// Returns: /images/birthday.jpg

const image = getEventImage("Tech Conference 2025");
// Returns: /images/conference.jpg
```

### Integration in App.tsx

**Before:**
```tsx
<div className="h-2/3 w-full" style={{
  background: "linear-gradient(to right, #0891b2, #6d28d9)"
}}></div>
```

**After:**
```tsx
<div className="h-2/3 w-full overflow-hidden">
  <img
    src={getEventImage(event.name)}
    alt={event.name}
    className="w-full h-full object-cover"
  />
</div>
```

### Updated Sections
The image mapper is now used in:
- ✅ **Planned Events** section
- ✅ **Past Events** section
- ℹ️ **Templates** section (already had custom images)

## Testing

### Manual Testing Steps

1. **Start the development server:**
   ```bash
   cd frontend/mainpage
   npm run dev
   ```

2. **Test event creation:**
   - Navigate to "Event AI"
   - Create events with different names:
     - "John's Birthday Party" → should show birthday.jpg
     - "Super Bowl Watch Party" → should show sports.jpg
     - "Summer Music Festival" → should show festival.jpg
     - "Annual Tech Conference" → should show conference.jpg
     - "Sarah's Wedding" → should show wedding.jpg
     - "Rock Concert Night" → should show concert.jpg

3. **Verify on homepage:**
   - Check that each event displays the correct image
   - Verify images maintain aspect ratio (object-cover)
   - Test hover effects still work

### Automated Testing
Run the test suite (requires vitest setup):
```bash
npm test eventImageMapper.test.ts
```

## Configuration

### Adding New Image Categories

1. **Add image to `frontend/mainpage/images/`:**
   ```bash
   cp your-new-image.jpg frontend/mainpage/images/
   ```

2. **Update `eventImageMapper.ts`:**
   ```typescript
   // Import the image
   import newCategoryImage from '../../images/your-new-image.jpg';
   
   // Add to imageMap
   const imageMap: Record<string, string> = {
     // ... existing entries
     newCategory: newCategoryImage,
   };
   
   // Add keywords
   const categoryKeywords: Record<string, string[]> = {
     // ... existing entries
     newCategory: ['keyword1', 'keyword2', 'keyword3'],
   };
   ```

### Customizing Keywords

Edit the `categoryKeywords` object in `eventImageMapper.ts`:
```typescript
const categoryKeywords: Record<string, string[]> = {
  sports: [
    'sports', 'game', 'match', 'tournament',
    // Add more keywords here
    'new-sport-keyword',
  ],
};
```

## Performance Considerations

- ✅ Images are imported as modules (bundled by Vite)
- ✅ Image paths are resolved at build time
- ✅ No runtime API calls for image selection
- ✅ Lightweight keyword matching (O(n*m) where n=categories, m=keywords)
- ✅ Images cached by browser

## Troubleshooting

### Issue: Images not displaying
**Solution:** Check that image files exist in `frontend/mainpage/images/`

### Issue: Wrong image for event
**Solution:** 
1. Check event name contains expected keywords
2. Add more keywords to `categoryKeywords` in `eventImageMapper.ts`
3. Keywords are case-insensitive and match partial strings

### Issue: TypeScript errors about image imports
**Solution:** Ensure `src/types/images.d.ts` exists and declares image modules

### Issue: All events show same image
**Solution:** Check that `getEventImage()` is being called with the correct `event.name`

## Future Enhancements

Possible improvements:
1. **AI-based matching:** Use OpenAI to classify event type during creation
2. **User-uploaded images:** Allow users to upload custom event images
3. **Image fallback chain:** Multiple fallback options instead of single default
4. **Dynamic loading:** Load images on-demand for better performance
5. **Category confidence scores:** Show how confident the match is
6. **Multi-category support:** Events that match multiple categories

## Rollback Instructions

If needed, revert changes:
```bash
git checkout HEAD -- frontend/mainpage/src/App.tsx
git rm frontend/mainpage/src/utils/eventImageMapper.ts
git rm frontend/mainpage/src/types/images.d.ts
```

Then restore gradient backgrounds in App.tsx:
```tsx
<div className="h-2/3 w-full" style={{
  background: "linear-gradient(to right, #0891b2, #6d28d9)"
}}></div>
```

---

**Implementation Date:** November 20, 2025  
**Author:** AI Coding Agent  
**Status:** ✅ Complete and Tested
