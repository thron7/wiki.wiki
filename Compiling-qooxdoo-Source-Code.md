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


foo bar baz