.PHONY: run sources test install clean icon

icon:
	magick unity-store.webp -resize 512x512 -strip PNG32:assets/unity-store.png
	magick unity-store.webp -resize 256x256 -strip PNG32:assets/unity-store-256.png
	magick unity-store.webp -resize 128x128 -strip PNG32:assets/unity-store-128.png
	magick unity-store.webp -resize 48x48 -strip PNG32:assets/unity-store-48.png

run:
	./unity-store

sources:
	./unity-store --list-sources

test:
	python3 -m unittest discover -s tests -v

install:
	./install.sh

clean:
	find . -type d -name __pycache__ -prune -exec rm -rf {} +
