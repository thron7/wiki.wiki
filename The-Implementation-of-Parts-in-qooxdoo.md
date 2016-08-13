There is plenty of documentation on how to [use parts in qooxdoo](http://www.qooxdoo.org/5.0.1/pages/development/parts_overview.html). This is my account on the implementation of parts as I worked on qooxdoo's build tool, the Generator, for quite some time. The implementation of the ideas that follow below was one of the intellectually most challenging exercises in my entire career.

### Motivation for Parts

Parts are a means for lazy loading of application code. This means faster application start-up time, lower memory footprint and less bandwidth consumption if a part is not loaded. Classical examples for such a part are a complex configuration dialog, a specialized editor, or a form that is part of a tabview. All these examples are elements in the application that need not be present at the very moment the application is started, but are rather dedicated features that are only brought up on demand, in a special situation, or in some concrete workflow, and can usually be loaded on a as-needed basis. Another application area is localization data where the user chooses e.g. in a login dialog the language to use, and then only those language strings are loaded as a separate part. During my time I've seen an application consisting of around 1,000 qooxdoo classes, with 120,000 - 150,000 lines of application code, and around 15 defined parts.

Remember that the motiviation for parts stem from a time where both download times over the Internet as well as browser performance were serious impediments to user-perceived performance.

### Overview

Parts are defined in the application's config.json and are created during the Generator when it produces the runable application. They apply equally to the "source" and "build" version of the application. Using parts is not transpartent to the application code: If you decide to use parts you have to instrument the your code to load the various parts at suitable places, by calling into qooxdoo's runtime.

On the technical level each part is identified by (usually) one application class, e.g. the dialog widget that is at the top of the widget hierarchy of a configuration dialog. That means that the part is technically this main class and the classes it depends on. These required classe usually comprise of both other application classes and framework classes. The aim for the generation of parts is to pack up these part classes in a way that makes them easy to load on demand, and without breaking other parts of the application that have similar dependencies.

To get to the nitty-gritty, the generation of parts is divided into two basic steps:
*   Basic part generation
*   Optimization

I will write about both steps in turn.

### Basic Part Generation

#### Packages

Once you have a mapping of parts to their classes, the question arises how to organize these classes for loading. Or, to put it in other words, what the unit of loading should be once a part is requested in the client.

You could provide each class in its own file for loading, and then maintain the list of classes for each part at runttime so if a part is requested you could load all the required classes. But that would result in a lot of network requests to load each class individually.

So the decision was made to collect classes into larger units that could be loaded at once, in a single network request. These units of loading were called **packages**, and are the files that the Generator actually produces. Now the runtime maintains a mapping of parts to packages, and loads corresponding packages when a part is requested.

#### Calculating the Class Dependencies of a Part

How the config.json entries are evaluated. Which classes are excluded from the part dependencies, although there exist dependencies from classes that are already included in the part.

#### The Mapping of Classes to Packages

The stroke of genius now was (I can say that as it wasn't mine) to use an equivalence relation to group classes in packages: **All the classes that are required by the same parts go into the same package**. For example, if you have five parts the classes required by the first, second and forth part would make up a package, as would the classes that are required by the third, forth and fifth part, as would the classes that are only required by the second part. This has a few consequences:

* The maximum number of possible packages can be directly calculated from the number of parts. It is **2 \*\* (#parts) -1** (two to the power of the number of parts, minus one). E.g. if you have 3 parts you have potentially one package for classes that are required by all parts (think: qx.Class), three packages for classes that are only required by a single part, and packages for part combinations 1-2, 2-3 and 1-3. Makes 7.
* This is the maximum number. For concrete application the actual number can easily be less as not all possible combinations of common dependencies actually exist between parts.
* An application that doesn't use parts in its configuration can still be viewed as an application implicitely defining a single part that comprises all required classes. Hence it can be viewed as a trivial corner case of applications with parts, and it is implemented like that.

Now the runtime of qooxdoo has to maintain a mapping of parts to packages, and when a part is requested load the packages that are not already loaded.

#### Dependency Ordering

The classes of an application are in dependency relations among each other, and this dependency relation defines a (partial) ordering of the classes which has to be observed when the classes are loaded in the client (otherwise you would get 'undefined symbol' exceptions in the browser). The dependency relationship carries over to the packages. A package depends on other packages in the same way as the classes in that package depend on the classes in those other packages. If a class in the first package depends on another class in a second package, the second package belongs to the set of required packages of the first package. The definition of packages along the equivalence relation creates an ordering of the packages where more specific packages (e.g. a package that is only required by a single part) depend on packages with more general classes, which are used in more parts. So the more general packages need to be loaded first, are more likely to be loaded when a part is requested, and the more specific packages are to be loaded later. Of course, each classes in a package have to be ordered too.

So this is the basic idea how parts are implemented in the Generator. But it turns out that this basic partitioning results in a relatively high number of packages which means, you need more server requests to load a single part. This issue is addressed in the optimization phase.

### Optimization of Parts

The idea of the optimization phase is to merge packages together to have fewer packages, in order to reduce the overall number of network requests (This is often called *"part collapsing"*). Merging is done such that a more specific package is merged into a more general one. More specifically, packages are merged into those packages that are required in the same set of parts (and some more). As a consequence you could simply remove the more specific package from the list of all affected parts, as its classes would now automatically be provided by the more general package. The price is only that some packages requiring the more general package would now also load classes they actually don't need.

Of course you can continue this process until you have again a single, big package that contains all classes of the app, so the challenge is to guard this process with constraints so that it doesn't overshoot. The Generator configuration for parts has various keys that deal with that problem. The general strategy is to stop the process as soon as some criterion is fulfilled, e.g. no packages are smaller than a given size, or a package is a localization package that is supposed to be left alone.

If you can predict the order in which parts of your application are loaded (e.g. because one part is only accessible through another part) the Generator can optimize more aggressively.