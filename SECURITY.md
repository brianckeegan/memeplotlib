# Security policy

## Supported versions

Only the newest release gets security fixes. To update, run
`pip install --upgrade memeplotlib`.

## Report a problem

Please don't open a public issue for a security problem. Use
[Report a vulnerability](https://github.com/brianckeegan/memeplotlib/security/advisories/new)
instead, which only the maintainers can see.

Say which version you use, what an attacker could do, and the shortest code that
shows it. Leave out your memegen API key.

## What memeplotlib sends and stores

- Templates come from [api.memegen.link](https://api.memegen.link). When that service
  draws the meme, it receives the captions as part of a web address.
- A memegen API key goes only to that service, in a header.
- Downloaded pictures and finished memes are kept in a cache folder on your computer.
- The MCP server can read picture files that the assistant names, and write new files.
  It doesn't replace existing files unless it is told to.

Problems in the memegen service itself belong to
[its own project](https://github.com/jacebrowning/memegen).
