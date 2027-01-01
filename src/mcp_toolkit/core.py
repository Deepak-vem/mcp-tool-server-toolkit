"""Typed tool registry and dispatcher."""
from __future__ import annotations
from dataclasses import dataclass
from typing import Any, Callable
TYPES={"string":str,"number":(int,float),"integer":int,"boolean":bool,"array":list,"object":dict}
@dataclass
class Tool:
    name:str; description:str; input_schema:dict; handler:Callable[...,Any]
class ToolRegistry:
    def __init__(self): self.tools={}
    def register(self,tool:Tool):
        if tool.name in self.tools: raise ValueError("duplicate tool")
        self.tools[tool.name]=tool
    def list_tools(self)->list[dict]:
        return [{"name":t.name,"description":t.description,"inputSchema":t.input_schema} for t in self.tools.values()]
    def call(self,name:str,arguments:dict)->dict:
        if name not in self.tools: return {"ok":False,"error":"unknown_tool"}
        tool=self.tools[name]; props=tool.input_schema.get("properties",{}); required=tool.input_schema.get("required",[])
        for field in required:
            if field not in arguments: return {"ok":False,"error":f"missing:{field}"}
        for field,value in arguments.items():
            expected=props.get(field,{}).get("type")
            if expected and not isinstance(value,TYPES[expected]): return {"ok":False,"error":f"type:{field}"}
            if expected=="boolean" and not isinstance(value,bool): return {"ok":False,"error":f"type:{field}"}
        try: return {"ok":True,"result":tool.handler(**arguments)}
        except Exception as exc: return {"ok":False,"error":str(exc)}
def calculator_registry()->ToolRegistry:
    r=ToolRegistry(); r.register(Tool("add","Add two numbers",{"type":"object","properties":{"a":{"type":"number"},"b":{"type":"number"}},"required":["a","b"]},lambda a,b:a+b)); return r
