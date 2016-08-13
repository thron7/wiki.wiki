There is plenty of documentation on how to [use parts in qooxdoo](http://www.qooxdoo.org/5.0.1/pages/development/parts_overview.html). This is my account on the implementation of parts as I worked on qooxdoo's build tool, the Generator, for quite some time.

### Motivation

Parts are a means for lazy loading of application code. This means faster application start-up time, lower memory footprint and less bandwidth consumption if a part is not loaded. 