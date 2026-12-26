# Run outputs

Every command writes exclusively into a new output directory. Completed output
files are not overwritten. This directory's generated runs are ignored by Git.
Immutable numeric/model inputs are packaged inside the installed Python module;
scientific code is never imported from run outputs.

Synthetic horizon-limited demos, full energy-limited development missions,
archived figure reproduction and timing runs have distinct receipt scopes.
