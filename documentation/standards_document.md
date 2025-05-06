**Code Formatting and Naming Conventions**
* Class names in PascalCase
* Method names in snake case
* Variable names in kebab case

**Comments and Documentation**
* Classes and functions include docstrings specifying function, parameters, and return
* Inline comments used to explain purpose of specific lines of code

**Version Control Workflow**
* Separate Git branches created for each new feature, bugfix, documentation etc.
* Branches follow naming conventions from lecture
  * feature/feature-name
  * bugfix/bug-name
  * docs/documentation-stage
* Commit messages are meaningful and succinctly describe the work done/changes made
* When work in individual branch is completed, changes are pushed to Github team repository
* Pull request is created, code is reviewed, and any automated workflows are run
* Pull request is merged into main branch

**Design and Structure**
* Separate files directory for each page of the website, each directory contains relevant forms and views files
* HTML files placed in templates folder
* Images, fonts, and css files placed in static folder

**Tooling for FrontEnd Development**
* HTMLHint: Linter for HTML
* Stylelint: Linter for CSS
* Run manually during early development stages due to issues with HTMLHint and Jinja2 conflicting
* HTMLHint and Stylelint integrated with CI/CD workflow via Github Actions

**Tooling for BackEnd Development**
* Pylint: Linter for Python
* Docker used to containerise and run the app

**Testing**

**Security**

**Performance**