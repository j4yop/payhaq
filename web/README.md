# PayHaq landing page (Vercel)

Static, zero-build page. It links to the live Gradio demo, the GitHub repo, and the release video.

```bash
cd web
npx vercel        # preview
npx vercel --prod # production
```

The Gradio app itself is **not** deployed on Vercel: it needs a long-running Python server, and the
tuned 4B extractor needs Apple Silicon/MLX or a GPU. Use Hugging Face Spaces (or Render/Railway/Fly)
for the app and Vercel for this page.
