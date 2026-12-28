#!/usr/bin/env python3

import asyncio

from searchViz.Game import Game


def main():
    asyncio.run(Game().run())


if __name__ == "__main__":
    main()
