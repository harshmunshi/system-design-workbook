# Resources

Additional resources to help you master system design and Python.

## 📚 Books

### System Design
- **Designing Data-Intensive Applications** by Martin Kleppmann
- **System Design Interview** by Alex Xu
- **Building Microservices** by Sam Newman
- **Web Scalability for Startup Engineers** by Artur Ejsmont

### Python
- **Fluent Python** by Luciano Ramalho
- **Python Cookbook** by David Beazley and Brian K. Jones
- **Effective Python** by Brett Slatkin

## 🌐 Online Resources

### System Design
- [System Design Primer](https://github.com/donnemartin/system-design-primer)
- [ByteByteGo YouTube Channel](https://www.youtube.com/@ByteByteGo)
- [Gaurav Sen's System Design Series](https://www.youtube.com/watch?v=xpDnVSmNFX0&list=PLMCXHnjXnTnvo6alSjVkgxV-VH6EPyvoX)

### Python
- [Real Python](https://realpython.com/)
- [Python Official Documentation](https://docs.python.org/3/)
- [Python Type Hints](https://peps.python.org/pep-0484/)

### Specific Technologies
- [FastAPI Documentation](https://fastapi.tiangolo.com/)
- [Pydantic Documentation](https://docs.pydantic.dev/)
- [SQLAlchemy Tutorial](https://docs.sqlalchemy.org/en/20/tutorial/)
- [Redis Documentation](https://redis.io/docs/)

## 🎥 Video Courses

- [MIT 6.824: Distributed Systems](https://www.youtube.com/playlist?list=PLrw6a1wE39_tb2fErI4-WkMbsvGQk9_UB)
- [ArjanCodes YouTube Channel](https://www.youtube.com/@ArjanCodes) - Advanced Python
- [mCoding YouTube Channel](https://www.youtube.com/@mCoding) - Python Deep Dives

## 🛠️ Tools & Technologies

### Development Tools
- [Postman](https://www.postman.com/) - API testing
- [Redis Insight](https://redis.com/redis-enterprise/redis-insight/) - Redis GUI
- [DBeaver](https://dbeaver.io/) - Database management

### Diagramming
- [Excalidraw](https://excalidraw.com/) - Hand-drawn style diagrams
- [Draw.io](https://www.drawio.com/) - Professional diagrams
- [Mermaid](https://mermaid.js.org/) - Diagrams as code

## 🎯 Practice Platforms

- [LeetCode System Design](https://leetcode.com/discuss/interview-question/system-design)
- [Exercism Python Track](https://exercism.org/tracks/python)
- [HackerRank Python](https://www.hackerrank.com/domains/python)

## 📝 Blogs & Articles

### System Design
- [High Scalability Blog](http://highscalability.com/)
- [Martin Fowler's Blog](https://martinfowler.com/)
- [Netflix Tech Blog](https://netflixtechblog.com/)
- [Uber Engineering Blog](https://eng.uber.com/)

### Python
- [Dan Bader's Blog](https://dbader.org/)
- [Ned Batchelder's Blog](https://nedbatchelder.com/blog/)
- [Python Speed Blog](https://pythonspeed.com/)

## 🔍 Cheat Sheets

### Python Type Hints
```python
from typing import List, Dict, Optional, Union, Callable, TypeVar, Generic

# Basic types
name: str = "Alice"
age: int = 30
scores: List[float] = [95.5, 87.3, 92.1]
config: Dict[str, int] = {"timeout": 30}

# Optional and Union
maybe_value: Optional[str] = None  # same as Union[str, None]
mixed: Union[int, str] = 42

# Callable
def apply(func: Callable[[int], str], value: int) -> str:
    return func(value)

# Generics
T = TypeVar('T')
def first(items: List[T]) -> Optional[T]:
    return items[0] if items else None
```

### Dataclass Quick Reference
```python
from dataclasses import dataclass, field
from typing import List

@dataclass
class Person:
    name: str
    age: int
    hobbies: List[str] = field(default_factory=list)
    
    def __post_init__(self):
        if self.age < 0:
            raise ValueError("Age cannot be negative")
```

### Pydantic Quick Reference
```python
from pydantic import BaseModel, Field, validator

class User(BaseModel):
    username: str = Field(..., min_length=3, max_length=20)
    email: str
    age: int = Field(ge=0, le=120)
    
    @validator('email')
    def validate_email(cls, v):
        if '@' not in v:
            raise ValueError('Invalid email')
        return v.lower()
    
    class Config:
        validate_assignment = True
```

## 🎓 Advanced Topics (Post-Workbook)

After completing this workbook, explore:

### Distributed Systems
- Consensus algorithms (Raft, Paxos)
- Distributed transactions (2PC, Saga)
- Service mesh (Istio, Linkerd)
- Observability (metrics, logging, tracing)

### Advanced Python
- Metaclasses and descriptors
- Async programming patterns
- C extensions and performance optimization
- Type checking with mypy

### DevOps & Infrastructure
- Kubernetes and container orchestration
- CI/CD pipelines
- Infrastructure as Code (Terraform)
- Monitoring and alerting (Prometheus, Grafana)

## 💬 Community

- [Python Discord](https://discord.gg/python)
- [r/Python](https://www.reddit.com/r/Python/)
- [r/ExperiencedDevs](https://www.reddit.com/r/ExperiencedDevs/)
- [Stack Overflow](https://stackoverflow.com/questions/tagged/python)

## 📧 Stay Updated

Subscribe to:
- [Python Weekly Newsletter](https://www.pythonweekly.com/)
- [Pycoders Weekly](https://pycoders.com/)
- [Real Python Newsletter](https://realpython.com/newsletter/)

---

Have a resource to add? Contributions are welcome!

