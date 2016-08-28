Compiling qooxdoo Source Code
=============================

The job of the compiler is traditionally to de-serialize source text (parsing, compiler frontend), do some work on the resulting AST (checks, transformations, optimization), and serialize the AST again in some sequential form that is consumable by a (virtual) machine (compiler backend). (Technically, this should be called a *transpiler* rather than a compiler, as the produced output language is the same as the input language (and therefore on the same level of abstraction); but nobody apart from compiler writers understands the term "transpiler" so I stick with the much more familiar term "compiler".) Let's look at these phases in the context of qooxdoo, with special attention to how a phase can be realized. This should also help to identify modules that can be independently implemented, or plugged in from NPM:

* *phase*: Parsing
    * *aim*: produce abstract syntax tree
        * *impl*: esparse, acorn, self-written TDOP parser
    * *aim*: produce concrete syntax tree
        * *impl*: self-written TDOP parser
* *phase*: AST-work
    * dependency analysis
        * *aim*: identify unresolved symbols this code depends on
            * *impl*: self-written dependency analysis
    * lint
        * *aim*: check for common pitfalls in code
            * *impl*: eslint, self-written linter
    * hints
        * *aim*:
            * provide API documentation
            * aid class dependencies
            * aid lint process (e.g. through ignores)
                * *impl*: self-written hint system (this should probably be broken up along use cases, e.g. API documentation, class dependencies, asf.)
    * transformations
* *phase*: Output Generation
    * *aim*: produce serialized output for consumption (VM, humans)

Parsing
-------

The Generator uses two different parsers, depending on the task at hand:

* a parser to create an abstract syntax tree (AST), if the target is a VM (like a browser, or Node.js)
* a parser to create a concrete syntax tree (CST), if the target is a human (pretty-printing)

The AST is the major syntax tree and is used in all cases except for pretty-printing. It is used to analyze the code, do all optimizations on it, and produce output code that is intended for a machine.

After years of experimentation it turned out that this syntax tree is too abstract to cater for all the needs when it comes to pretty-printing (regular formatting) of code. E.g. the AST would strip many lexems like parentheses and braces so it was impossible to know which position these lexems had in the original code. The CST retains all lexems from the source text, with their original position - line and column number, and so it is possible to be much more precise when serializing the tree back again (E.g., with the AST it is generally not possible to just re-create the original formatting of a text).

Although both parsers are very similar and use the same parsing algorithm, they are necessarily different, duplicating maintenance efforts when fixing bugs, and more so when supporting newer versions of Ecmascript. I didn't find a straight-forward way to have the same grammar part with just two different sets of tree building rules.

But the result was very satisfying in the end. The CST approach allowed a maximum of potential formatting features while also allow to retain existing formatting.

Dependency Analysis
-------------------

This is probably the most qooxdoo-specific topic in this context (and pot. the main reason I'm writing this document).

qooxdoo is unique (AFAIK) in its way to identify dependencies without requiring that the programmer explicitely list them in his code. JavaScript does not come with anything like a module system where a programmer can express "I'm importing the symbols from this module, to use them in my own code". There is only one global, nested name space like a big directory tree. At any given point in the code you can reference anything else in this tree by just naming it. As this tree is dynamic the thing you are referencing must exist at the time your code is evaluated, otherwise you run into a runtime error.

But it's actually worse. Due to the dynamic nature of JS you cannot reliably infer from the code at hand (ie. through static analysis) what your code is actually referring to. In your code, you can call a method on an object that is being passed as a formal parameter to your method. By looking at your code there is no way of telling which class this parameter will resolve to at runtime. That is, you cannot in general say which data object your depends on to run successfully (It could actually be created on the fly during runtime).

The general solution to that is an explicte `require` system, like the ATM `requirejs`. Programmers need to load the require system first, and can then use the global `require` function to express which modules their code depend upon. It is an explicit system, and references to other modules are resolved at runtime.

But how does qooxdoo overcome this? By relying on explicit, fully qualified references. When you invoke `qx.Class.define` in your code, the compiler knows you need the `qx.Class` class for your code to work. When you instantiate an object with `var o = new qx.ui.basic.Image()` the compiler can infer the same information for `qx.ui.basic.Image`. There is no special funtion you call to express your dependencies. Due to the Java-like nested package structure and CLASSPATH-like search paths, the compiler can immediately check for the availability of a class, and include it in the current build. The system is (more) implicit, and references to other classes can be resolved at compile time. 

Compiler Driver
---------------

It's important to understand that the compiler has a dedicated job (even considering its various phases) but needs to be embedded in a process that does all the collateral stuff:

* Finding source code files on disk
    * to feed them into the compiler
    * know libraries
* Capturing and managing compiler output
    * e.g. collecting optimized code in an .js file
    * do this for several parts/packages
    * print pretty code to the screen or direct to source file
* Providing meta information for some of the compiler tasks
    * e.g. list of known classes, to check for unknowns

Let's call this part of the tool chain the **compiler driver**. Here is roughly how it works for the *build* version of an application:

* The driver runs through all libraries of this job and collects from them a list of all known classes.
* It retrieves the start class(es) of the application, given in the *include* config key of the build job. These are put in an initial list of classes going into this build.
* The driver then passes each class in the list to the compiler. The compiler parses the class file and returns a list of unresolved symbols.
* The compiler uses the list of all known classes, a list of JS built-ins, and the JSDoc annotations in the code to decide what to regard as "unresolved". If a symbol cannot be settled this way, an "unresolved symbol" error is thrown and the process stops.
* The remaining symbols are mapped to other class files using the list of all known classes, added to the list, and the process continues.

This way all transitive dependencies are explored and their respective classes added to the class list. The process terminates when the driver arrives at classes that have no further dependencies (e.g. qx.Bootstrap).

Now that we know which classes need to go into this build, this is how we proceed:

* The class list is *dependency-sorted* so that for every class all classes that this class depends on come earlier in the list.
* For each class, its syntax tree is optimized according to the optimization settings of this build.
* The driver then requests the compressed and serialized form for each of those trees, and concatenates them into the output file, usually *build/script/\<application\>.js*.
