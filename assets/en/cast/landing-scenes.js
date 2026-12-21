// Photographs are assigned to a scene and a widget id, independent of layout size.
(function () {
  const scenes = {
  "hero": {
    "bom-friends": {
      "img": "/assets/cast/scenes/rehearsal.webp",
      "title": "Before practice"
    },
    "bom-practice": {
      "img": "/assets/cast/scenes/dance-break.webp",
      "title": "Out for some fresh air"
    },
    "taeyul-pocket": {
      "img": "/assets/cast/scenes/train.webp",
      "title": "First roll, pulled out on the train"
    },
    "taeyul-friends": {
      "img": "/assets/cast/scenes/coast.webp",
      "title": "One shot by the sea"
    },
    "taeyul-post": {
      "img": "/assets/cast/scenes/crosswalk.webp"
    },
    "nuri-pocket": {
      "img": "/assets/cast/scenes/book-tabs.webp",
      "title": "Marking every page I read"
    },
    "nuri-friends": {
      "img": "/assets/cast/scenes/library-window.webp",
      "title": "Sitting by the window"
    },
    "nuri-post": {
      "img": "/assets/cast/scenes/bookshop.webp"
    },
    "gyeol-practice": {
      "img": "/assets/cast/scenes/record-shop.webp",
      "title": "First song I heard in the shop"
    },
    "gyeol-friends": {
      "img": "/assets/cast/scenes/quiet-table.webp",
      "title": "Sounds left on the table"
    },
    "gyeol-post": {
      "img": "/assets/cast/scenes/black-shoes.webp"
    },
    "yeoul-pocket": {
      "img": "/assets/cast/scenes/evening-river.webp",
      "title": "Sounds by the river"
    },
    "yeoul-friends": {
      "img": "/assets/cast/scenes/after-hours.webp",
      "title": "A walk after the jam"
    },
    "yeoul-post": {
      "img": "/assets/cast/scenes/sunlit-curtain.webp"
    },
    "ian-pocket": {
      "img": "/assets/cast/scenes/shoe-circle.webp",
      "title": "Today’s sneakers lineup"
    },
    "ian-friends": {
      "img": "/assets/cast/scenes/river-run.webp",
      "title": "A lap by the river"
    },
    "ian-post": {
      "img": "/assets/cast/scenes/court-steps.webp"
    },
    "seori-practice": {
      "img": "/assets/cast/scenes/clay-workshop.webp",
      "title": "At the workbench"
    },
    "seori-friends": {
      "img": "/assets/cast/scenes/market.webp",
      "title": "The market we stopped by"
    },
    "seori-post": {
      "img": "/assets/cast/scenes/bag-charms.webp"
    },
    "bom-meme": {
      "img": "/assets/cast/scenes/bom-meme-motion.webp",
      "still": "/assets/cast/scenes/bom-reaction-poster.webp",
      "meme": true,
      "fit": "cover",
      "title": "The moment I nailed the choreo"
    },
    "taeyul-meme": {
      "img": "/assets/cast/scenes/taeyul-meme-motion.webp",
      "still": "/assets/cast/scenes/taeyul-reaction-poster.webp",
      "meme": true,
      "fit": "cover",
      "title": "Earphones on the way to school"
    },
    "nuri-meme": {
      "img": "/assets/cast/scenes/nuri-meme-motion.webp",
      "still": "/assets/cast/scenes/nuri-reaction-poster.webp",
      "meme": true,
      "fit": "cover",
      "title": "Break time"
    },
    "gyeol-meme": {
      "img": "/assets/cast/scenes/gyeol-meme-motion.webp",
      "still": "/assets/cast/scenes/gyeol-reaction-poster.webp",
      "meme": true,
      "fit": "cover",
      "title": "Plans are set"
    },
    "yeoul-meme": {
      "img": "/assets/cast/scenes/yeoul-meme-motion.webp",
      "still": "/assets/cast/scenes/yeoul-reaction-poster.webp",
      "meme": true,
      "fit": "cover",
      "title": "Post-jam faces"
    },
    "ian-meme": {
      "img": "/assets/cast/scenes/ian-meme-motion.webp",
      "still": "/assets/cast/scenes/ian-reaction-poster.webp",
      "meme": true,
      "fit": "cover",
      "title": "Stretching"
    },
    "seori-meme": {
      "img": "/assets/cast/scenes/seori-meme-motion.webp",
      "still": "/assets/cast/scenes/seori-reaction-poster.webp",
      "meme": true,
      "fit": "cover",
      "title": "Group photo day"
    },
    "bom-video": {
      "img": "/assets/cast/scenes/bom-clip.webp"
    },
    "taeyul-video": {
      "img": "/assets/cast/scenes/taeyul-clip.webp"
    },
    "nuri-video": {
      "img": "/assets/cast/scenes/nuri-clip.webp"
    },
    "gyeol-video": {
      "img": "/assets/cast/scenes/gyeol-clip.webp"
    },
    "yeoul-video": {
      "img": "/assets/cast/scenes/yeoul-clip.webp"
    },
    "ian-video": {
      "img": "/assets/cast/scenes/ian-clip.webp"
    },
    "seori-video": {
      "img": "/assets/cast/scenes/seori-clip.webp"
    },
    "bom-song": {
      "title": "CRASH",
      "artist": "ALLDAY PROJECT",
      "img": "/assets/cast/scenes/album-07-jiu-r24.webp",
      "url": "https://www.youtube.com/watch?v=lQ-w9M447w0",
      "ytId": "lQ-w9M447w0",
      "provider": "YouTube",
      "playback": "youtube"
    },
    "taeyul-song": {
      "title": "Nostalgia",
      "artist": "BIG Naughty",
      "img": "/assets/cast/scenes/album-04-jaemin-r24.webp",
      "url": "https://www.youtube.com/watch?v=fVI9nKLrbCc",
      "ytId": "fVI9nKLrbCc",
      "provider": "YouTube",
      "playback": "youtube"
    },
    "nuri-song": {
      "title": "From This Star",
      "artist": "IU",
      "img": "/assets/cast/scenes/album-01-haeun-r24.webp",
      "url": "https://www.youtube.com/watch?v=nP1xjFX86Po",
      "ytId": "nP1xjFX86Po",
      "provider": "YouTube",
      "playback": "youtube"
    },
    "gyeol-song": {
      "title": "Mise-en-scène",
      "artist": "EPIK HIGH, DAVICHI",
      "img": "/assets/cast/scenes/album-08-seoyun-r24.webp",
      "url": "https://www.youtube.com/watch?v=F_EGihOgXsg",
      "ytId": "F_EGihOgXsg",
      "provider": "YouTube",
      "playback": "youtube"
    },
    "yeoul-song": {
      "title": "Embers (Still)",
      "artist": "N.Flying",
      "img": "/assets/cast/scenes/album-02-jun-r24.webp",
      "url": "https://www.youtube.com/watch?v=gYAduKnFHG4",
      "ytId": "gYAduKnFHG4",
      "provider": "YouTube",
      "playback": "youtube"
    },
    "ian-song": {
      "title": "BiiiG",
      "artist": "BIGBANG",
      "img": "/assets/cast/scenes/album-06-dohyun-r24.webp",
      "url": "https://www.youtube.com/watch?v=L8ZnXgbyUuc",
      "ytId": "L8ZnXgbyUuc",
      "provider": "YouTube",
      "playback": "youtube"
    },
    "seori-song": {
      "title": "Pretty Girl",
      "artist": "RESCENE",
      "img": "/assets/cast/scenes/album-03-sora-r24.webp",
      "url": "https://www.youtube.com/watch?v=qZlu2j2SiBA",
      "ytId": "qZlu2j2SiBA",
      "provider": "YouTube",
      "playback": "youtube"
    },
    "yeoul-extra": {
      "title": "The Way Back",
      "songs": [
        {
          "title": "seasons",
          "art": "/assets/cast/scenes/album-seasons.webp"
        },
        {
          "title": "For Lovers Who Hesitate",
          "art": "/assets/cast/scenes/album-lovers.webp"
        },
        {
          "title": "Ditto",
          "art": "/assets/cast/scenes/album-ditto.webp"
        }
      ]
    }
  },
  "feed": [
    {
      "img": "/assets/cast/scenes/rain-on-glass.webp",
      "title": "By the window on a rainy day"
    },
    {
      "img": "/assets/cast/scenes/coastal-light.webp",
      "title": "Light by the sea"
    },
    {
      "img": "/assets/cast/scenes/subway-platform.webp",
      "title": "Waiting for the train"
    },
    {
      "img": "/assets/cast/scenes/flower-market.webp",
      "title": "Wandering the flower market"
    },
    {
      "img": "/assets/cast/scenes/pottery.webp",
      "title": "Hands at the pottery wheel"
    },
    {
      "img": "/assets/cast/scenes/street-night.webp",
      "title": "Night walk"
    }
  ],
  "draft": {
    "taeyul-pocket": {
      "img": "/assets/cast/scenes/station-film.webp",
      "title": "Window seat"
    },
    "taeyul-friends": {
      "img": "/assets/cast/scenes/skate-stop.webp",
      "title": "When we sat and rested together"
    },
    "taeyul-meme": {
      "img": "/assets/cast/scenes/typing-loop-v2-motion.webp",
      "still": "/assets/cast/scenes/typing-loop-v2-poster.webp",
      "title": "Taking a breather",
      "fit": "cover",
      "meme": true
    }
  },
  "space": {
    "gyeol-practice": {
      "img": "/assets/cast/scenes/desk-records.webp",
      "title": "A lap around the shop at night"
    },
    "gyeol-friends": {
      "img": "/assets/cast/scenes/studio-rain.webp",
      "title": "Light falling on the workbench"
    },
    "gyeol-meme": {
      "img": "/assets/cast/scenes/reading-loop-v2-motion.webp",
      "still": "/assets/cast/scenes/reading-loop-v2-poster.webp",
      "title": "Today’s star",
      "fit": "cover",
      "meme": true
    },
    "gyeol-song": {
      "title": "You and I",
      "artist": "HANRORO",
      "img": "/assets/cast/scenes/record-you-and-i.webp",
      "url": "https://www.youtube.com/watch?v=Tos8R9Tcem8",
      "ytId": "Tos8R9Tcem8",
      "provider": "YouTube",
      "playback": "youtube"
    }
  },
  "roll": {
    "image": {
      "img": "/assets/cast/scenes/market-mug.webp",
      "title": "Coffee after work"
    },
    "together": {
      "frame": "#F6F2F0",
      "shots": [
        "/assets/cast/scenes/roll-studio.webp",
        "/assets/cast/scenes/roll-field.webp",
        "/assets/cast/scenes/roll-flowers.webp",
        "/assets/cast/scenes/roll-school.webp"
      ]
    },
    "video": "/assets/cast/scenes/skate-clip.webp",
    "gif": {
      "img": "/assets/cast/scenes/dance-loop-v2-motion.webp",
      "still": "/assets/cast/scenes/dance-loop-v2-poster.webp",
      "title": "In the practice room",
      "fit": "cover",
      "meme": true
    },
    "music": {
      "title": "You Just Wanna Have Fun",
      "artist": "Silica Gel",
      "img": "/assets/cast/scenes/record-silica.webp",
      "url": "https://www.youtube.com/watch?v=aex2IYM-Hpk",
      "ytId": "aex2IYM-Hpk",
      "provider": "YouTube",
      "playback": "youtube"
    },
    "playlist": {
      "title": "Today’s two songs",
      "songs": [
        {
          "title": "1111",
          "art": "/assets/cast/scenes/record-1111.webp"
        },
        {
          "title": "BLACKHOLE",
          "art": "/assets/cast/scenes/record-blackhole.webp"
        }
      ]
    },
    "guestbook": {
      "ownerAvatar": "/assets/cast/scenes/roll-notebook-owner.webp",
      "newCount": 1, "style": {"bg": "#6655d2"},
      "entries": [{"name":"Yeoul","handle":"yeoul","avatar":"/assets/cast/yeoul/avatar.webp","time":"just now","message":"Send me today’s jam recording 🎧"}]
    }
  },
  "ditto": {
    "img": "/assets/cast/scenes/alley-mirror-duo.webp",
    "title": "The two of us in an alley mirror"
  },
  "camcorder": {
    "img": "/assets/cast/scenes/sun-through-trees.webp",
    "title": "Sunlight through the trees"
  },
  "grid": [
    "/assets/cast/scenes/city-headphones.webp",
    "/assets/cast/scenes/street-green.webp",
    "/assets/cast/scenes/practice-room.webp",
    "/assets/cast/scenes/bakery-window.webp",
    "/assets/cast/scenes/cafe-window.webp",
    "/assets/cast/scenes/hall-mirror.webp"
  ]
};
  function widgets(scene, list) {
    return list.map(function (widget) {
      const chosen = scenes[scene][widget.id];
      if (!chosen) return widget;
      const data = widget.kind === 'music' ? chosen : Object.assign({}, widget.data, chosen);
      return Object.assign({}, widget, {data});
    });
  }
  window.DittoScenes = {widgets, grid:scenes.grid, feed:scenes.feed, roll:scenes.roll, ditto:scenes.ditto, camcorder:scenes.camcorder};
})();
