module.exports = {
  extends: ['@commitlint/config-conventional'],
  rules: {
    'type-enum': [2, 'always', [
      'feat', 'fix', 'docs', 'style', 'refactor', 'test', 'chore', 'graph', 'audit', 'expand'
    ]],
    'scope-enum': [2, 'always', [
      'unity', 'unity-ivan', 'unreal', 'blender', 'houdini',
      'davinci-resolve', 'godot', 'img2threejs',
      'bridge', 'graph', 'pipeline', 'agents', 'qa',
      'ci', 'docs', 'templates', 'skills', 'plugins', 'policies'
    ]],
    'subject-case': [2, 'always', 'lower-case'],
    'header-max-length': [2, 'always', 100]
  }
}
