#!/usr/bin/env python

##
# NAME
#  site-links.py  -- generate a directory tree as a nested list of Markdown links
#
# SYNTAX
#  $0 <path>   -- generate the links from <path> downwards. prints to STDOUT
#
# EXAMPLE
#  - run "./site-links.py . > Home.md"  in the directory of this script to
#                                       re-generate the table of contents
#  - git commit and push

import sys, os, optparse, codecs, re
import shutil

def emit_links(links):
    for link in links:
        print ("    " * link[0]), "* ", link[1]

def LinkGenerator():
    links = []
    cdeps = 0
    indent = ""

    while True:
        (relpath, feil, depth) = (yield)
        if relpath == None: break
        if feil == None:  # dir
            basename = os.path.basename(relpath)
            if basename == '.': continue
            md_link = "**%s**" % basename
        else:
            name, ext = os.path.splitext(feil)
            #link = os.path.join(relpath, name)
            link = name
            title = name.replace('-',' ')
            md_link = "[%s](%s)" % (title, link)

        links.append([depth, md_link])

    emit_links(links)
    yield  # to catch caller's .send(None)

def main(opts, args):
    droot = args[0]
    depth = 0

    linkGenerator = LinkGenerator()
    linkGenerator.send(None)               # init it

    # File iterator
    for relpath, dirs, files in os.walk(droot):
        if ".git" in dirs:
            dirs.remove('.git')

        depth = len(relpath.split(os.sep)) - 1
        linkGenerator.send((relpath, None, depth - 1))

        for feil in files:
            ext = os.path.splitext(feil)[1]
            if not ext == ".md":
              continue
            linkGenerator.send((relpath, feil, depth))

    # Finalize
    linkGenerator.send((None, None, None))    # finalize demodata.js

    return


if __name__ == '__main__':
    try:
        parser = optparse.OptionParser()

        (options, args) = parser.parse_args()

        main(options, args)

    except KeyboardInterrupt:
        print
        print "  * Keyboard Interrupt"
        sys.exit(1)
