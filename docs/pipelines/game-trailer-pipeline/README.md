# Game trailer pipeline

| Step | How |
|---|---|
| 1. Stills from Unity | `manage_camera` (`screenshot`) or `screenshot-game-view` |
| 1. Footage from Unity | Unity Recorder, by hand |
| 1. Footage from Godot | `godot --path <project> --write-movie out.avi` |
| 1. Footage from Unreal | Movie Render Queue, by hand |
| 2. Edit, grade and deliver | `docs/pipelines/video-post-production-pipeline` |

`templates/TPL_T4_trailer_resolve` has the folders and a checklist.
