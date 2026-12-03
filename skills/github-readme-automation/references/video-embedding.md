# GitHub Video Embedding

GitHub README doesn't support native video players. Use these workarounds:

## Method 1: YouTube Thumbnail Link
```markdown
[![Watch Demo](https://img.youtube.com/vi/VIDEO_ID/0.jpg)](https://www.youtube.com/watch?v=VIDEO_ID)
```
- Replace VIDEO_ID with your video ID
- Thumbnail shows as image, clicking opens YouTube
- Works for any YouTube video

## Method 2: GIF Preview
```markdown
![Video Preview](https://i.giphy.com/media/YOUR_GIF_ID.gif)
```
- Use GIF for short demo clips
- Auto-plays in README
- Good for UI demonstrations

## Method 3: Mux Direct Link
```markdown
[![Watch Video](https://mux.com/video/YOUR_VIDEO_ID/thumb.jpg)](https://mux.com/video/YOUR_VIDEO_ID)
```
- Mux-hosted videos
- Professional player interface
- Analytics available

## Best Practices
- Keep video under 60 seconds for README
- Use landscape 16:9 format
- Add caption explaining what viewer will see
- Test link before committing