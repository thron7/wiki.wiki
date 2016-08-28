The job of the compiler is traditionally to de-serialize source code text (**parsing**, compiler frontend), do some work on the resulting AST (checks, transformations, optimization), and serialize the AST again in some sequential form that is consumable by a (virtual) machine (compiler backend). Let's look at these phases in the context of qooxdoo, with special attention to how a phase can be realized:

* Parsing
  * esparse, acorn
* AST-work
  * lint
  * hints
  * transformations
    * 

foo bar baz