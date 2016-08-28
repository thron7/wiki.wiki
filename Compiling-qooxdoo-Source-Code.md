The job of the compiler is traditionally to de-serialize source code text (**parsing**, compiler frontend), do some work on the resulting AST (checks, transformations, optimization), and serialize the AST again in some sequential form that is consumable by a (virtual) machine (compiler backend). Let's look at these phases in the context of qooxdoo, with special attention to how a phase can be realized:

* **phase**: Parsing
  * **purpose**: produce syntax tree
  * esparse, acorn
* **phase**: AST-work
  * lint
  * hints
  * transformations
    * 
* **phase**: Output Generation
  * **purpose**: produce serialized output for consumption (VM, humans)

The Generator can produce two different syntax trees, depending on the current task:
* an **abstract** syntax tree, if the target is a VM (like a browser, or Node.js)
* a **concrete** syntax tree, if the target is a human (pretty-printing)


It's important to understand that the compiler has a dedicated job (even considering its various phases) but needs to be embedded in a processing tool that does all the collateral stuff:
* Finding source code files on disk
  * to feed them into the compiler
  * know libraries
* Capturing and managing compiler output
  * e.g. collecting optimized code in an <application>.js file
  * do this for several parts/packages
  * print pretty code to the screen or direct to source file
* Providing meta information for some of the compiler tasks
  * e.g. list of known classes, to check for unknowns