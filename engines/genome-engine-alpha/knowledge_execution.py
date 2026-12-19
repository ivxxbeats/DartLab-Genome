"""Attach reviewed evidence to registered execution without changing scientific inputs."""
from execution_registry import MAP,execute
def execute_with_knowledge(corpus,name,args):
    if name not in MAP:raise ValueError("unregistered engine")
    refs=corpus.retrieve(name)
    result=execute(name,args)
    result["knowledge"]={"references":[r["review"] for r in refs],"mode":"evidence_context_only","algorithm_changed":False}
    return result
