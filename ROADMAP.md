# Roadmap

What is missing, most useful first. Each line is done when somebody has run it and shown the result.

## Version 0.2.0 is done when

- [x] A stranger can clone it, run every check and install the plugin from the public address.
- [x] Every tool, action, path and link in the documents exists.
- [x] It holds no private data and no unused dependency.
- [ ] It has a tag and a release.

## Not tested yet

- [ ] LiDAR in the real place modeler with a real `.laz` file. So far only made-up points were read.
- [ ] The real place modeler with photos of the place, and with several agents at the same time.
- [ ] The Unreal plugin of [`lab/room-kit`](lab/room-kit/README.md), compiled and run with the real engine.
- [ ] The guide for [Unreal with agents](docs/guides/unreal-with-agents.md), followed step by step in the editor.
- [ ] `lab/room-kit` on Windows with MSVC.
- [ ] The starter projects for Unity and Unreal, opened in the version that their README names.

## Next

- [ ] Try `check-prop-geometry` with files exported by other programs.
- [ ] Ask BlendKit if the asset list may be refreshed from their API. Their `robots.txt` says no to automatic programs.
- [ ] Lessons about sound, animation and performance inside an engine. There are almost none.
- [ ] More free materials in the asset catalogue. It has 9.
- [ ] Turn a bridge from "plan only" into one that moves a real file. See [`lab/bridges`](lab/bridges/README.md).
- [ ] Publish the documentation as a website: enable Pages, then run the workflow "Deploy docs".

## Not planned

- Tests of the MCP servers with their programs open. They belong to other projects, which test them. We
  check that the tools we name exist in their source.
- A server that controls every program at once.
- Copies of the upstream projects. They stay as submodules.
