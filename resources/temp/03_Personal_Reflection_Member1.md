# Personal Reflection Statement
## Distributed Content Searching Project

**Student Name**: [Your Name Here]
**Student ID**: [Your ID]
**Date**: December 2025

---

## 1. My Contributions to the Project

### 1.1 Primary Responsibilities

**Design Phase**:
- Contributed to the initial system architecture design and network topology selection
- Researched flooding algorithms and TTL-based loop prevention mechanisms
- Helped design the protocol message formats following the project specification
- Participated in design document preparation and reviewed architectural diagrams

**Implementation Phase**:
- **Bootstrap Server** (`bootstrap_server.py`): Implemented the complete registration and unregistration protocol
  - Developed REG/REGOK message handling with proper error codes (9996-9999)
  - Implemented UNREG/UNROK functionality for graceful node departure
  - Added PRINT command for debugging node registry state
  - Ensured thread-safe access to the node registry using locks

- **Protocol Module** (`protocol.py`): Designed and implemented message parsing/formatting
  - Created MessageFormatter class for constructing protocol-compliant messages
  - Implemented MessageParser for validating and parsing incoming messages
  - Ensured all messages follow the `<length> <COMMAND> <params>` format
  - Added comprehensive error handling for malformed messages

- **Bootstrap Manager** (`bootstrap_manager.py`): Developed client-side bootstrap communication
  - Implemented registration logic with retry mechanisms
  - Added automatic unregistration on node shutdown
  - Handled error responses from bootstrap server appropriately

**Testing Phase**:
- Created test scripts for validating bootstrap server functionality
- Tested registration/unregistration with concurrent nodes
- Verified message format compliance using Netcat
- Debugged port conflict issues on macOS (AirPlay using port 5000)

![Bootstrap Server successfully running and managing node registry](img/01.bootstrap_server.png)

![Node registration process showing successful REG/REGOK message exchange](img/02.node_1_register.png)

![Multiple nodes registered - Bootstrap Server returning peer list for network formation](img/03.node_2_register.png)

**Documentation**:
- Wrote sections of README.md covering bootstrap server setup
- Documented protocol specification with examples
- Created troubleshooting guide for common issues

### 1.2 Technical Challenges Overcome

**Challenge 1: Protocol Message Length Calculation**
- **Issue**: Message length field must include its own 4 characters, leading to circular dependency
- **Solution**: Implemented iterative length calculation - first compute message without length, then calculate total including 4-digit length prefix
- **Learning**: Attention to protocol specification details is critical for interoperability

**Challenge 2: Thread-Safe Node Registry**
- **Issue**: Concurrent registration requests could corrupt the node registry
- **Solution**: Used Python threading.Lock() to protect critical sections during registry access
- **Learning**: Race conditions in distributed systems require careful synchronization

**Challenge 3: Cross-Platform Compatibility**
- **Issue**: Port 5000 conflicts with AirPlay on macOS; path separators differ between Windows/Linux
- **Solution**: Made ports configurable via command-line arguments; used os.path for cross-platform paths
- **Learning**: Always test on target deployment platforms early in development

### 1.3 Lines of Code / Time Contribution
- Estimated lines of code contributed: ~800 lines (across 3 modules)
- Time invested: ~40 hours total
  - Design: 8 hours
  - Implementation: 22 hours
  - Testing & debugging: 6 hours
  - Documentation: 4 hours

---

## 2. Other Team Members' Contributions

### 2.1 [Team Member 2 Name]
**Primary Focus**: File search implementation and routing logic

**Key Contributions**:
- Implemented the Search Engine module with flooding algorithm
- Developed duplicate query detection using (query_id, originator) caching
- Created TTL-based propagation control
- Implemented word-boundary matching for partial file name searches
- Developed the Routing Table module for neighbor management

**Collaboration**:
- Worked closely with Member 2 to ensure bootstrap-provided peers were correctly added to routing tables
- Helped debug JOIN/JOINOK message handling issues
- Reviewed search algorithm logic for correctness

**Strengths**:
- Strong algorithmic thinking and implementation skills
- Excellent debugging and problem-solving abilities
- Good code organization and documentation

### 2.2 [Team Member 3 Name]
**Primary Focus**: File management, transfer, and performance analysis

**Key Contributions**:
- Implemented File Manager with random content generation (2-10 MB)
- Developed SHA-256 hash computation and integrity verification
- Built REST API server using Flask for file downloads
- Created Statistics module for performance metrics collection
- Developed plot_stats.py for generating CDF plots and statistical analysis

**Collaboration**:
- Integrated file manager with search results for download functionality
- Helped design the statistics collection interface
- Collaborated on identifying key performance metrics

**Strengths**:
- Proficient with Flask and REST API development
- Strong data analysis and visualization skills (pandas, matplotlib)
- Detail-oriented in testing and validation

---

## 3. What I Learned from This Project

### 3.1 Technical Skills Acquired

**Distributed Systems Concepts**:
- **Overlay Networks**: Understanding of unstructured vs structured topologies
- **Flooding Algorithms**: How controlled flooding works with TTL and duplicate detection
- **Bootstrap Mechanisms**: Role of centralized discovery services in P2P systems
- **Network Protocols**: Designing and implementing custom network protocols

**Programming Skills**:
- **Socket Programming**: UDP socket communication in Python
- **Concurrent Programming**: Threading, locks, and race condition prevention
- **Protocol Design**: Message formatting, parsing, and error handling
- **Cross-Platform Development**: Handling OS-specific differences (ports, paths)

**Testing & Debugging**:
- **Network Debugging**: Using Netcat to test protocol compliance
- **Concurrent Testing**: Simulating multiple nodes on localhost
- **Error Simulation**: Testing with malformed messages and edge cases

### 3.2 Soft Skills Developed

**Teamwork & Collaboration**:
- Regular team meetings to synchronize on design decisions
- Code reviews to ensure quality and consistency
- Using Git for version control and collaboration
- Dividing responsibilities while maintaining integration awareness

**Project Management**:
- Breaking down complex project into manageable phases
- Time estimation and meeting deadlines
- Prioritizing features (MVP first, optimizations later)
- Documenting decisions for future reference

**Communication**:
- Explaining technical concepts to team members
- Writing clear documentation for users and developers
- Presenting design rationale in design document
- Seeking clarification on ambiguous requirements

### 3.3 Domain Knowledge Gained

**Distributed Systems Trade-offs**:
- **Simplicity vs Efficiency**: Flooding is simple but creates message overhead
- **Centralization vs Fault Tolerance**: Bootstrap simplifies join but creates dependency
- **Consistency vs Performance**: Synchronous routing table updates vs eventual consistency

**P2P Architecture Patterns**:
- Importance of graceful departure mechanisms (LEAVE protocol)
- Self-healing properties from local decisions
- Challenges of maintaining consistent global state

**Performance Analysis**:
- Importance of multiple metrics (latency, hops, messages, degree)
- CDF plots more informative than averages for skewed distributions
- Need for baseline comparison (before/after node removal)

---

## 4. What I Liked About This Project

### 4.1 Project Design
✅ **Phased Approach**: Breaking the project into 4 phases allowed incremental development and testing
✅ **Practical Relevance**: P2P file sharing is a real-world application (BitTorrent, IPFS)
✅ **Clear Specifications**: Protocol format and requirements were well-defined
✅ **Performance Focus**: Phase 4 analysis taught rigorous performance evaluation

### 4.2 Learning Experience
✅ **Hands-On Implementation**: Building from scratch provided deep understanding
✅ **Design Freedom**: We could make architectural choices (flooding vs structured routing)
✅ **Real Distributed Systems**: Experiencing actual network communication, not just simulation
✅ **Team Collaboration**: Working with teammates mirrored real software development

### 4.3 Technical Aspects
✅ **Multi-Protocol**: Combining UDP (search) and TCP (file transfer) taught protocol selection
✅ **Python Flexibility**: Python's socket and threading libraries made implementation accessible
✅ **Debugging Tools**: Netcat and terminal-based testing were valuable learning tools
✅ **Metrics Collection**: Building observability into the system from the start

---

## 5. What I Disliked / Challenges Faced

### 5.1 Project Structure Issues
❌ **Bootstrap Bottleneck**: Having a single bootstrap server is unrealistic; real P2P uses distributed discovery
❌ **Localhost Limitations**: Testing on localhost doesn't reveal real network issues (latency, packet loss)
❌ **Manual Node Startup**: Launching 10+ terminals manually is tedious; automated scripts would help

### 5.2 Technical Limitations
❌ **Flooding Inefficiency**: The flooding algorithm feels wasteful; structured routing (DHT) would be more interesting
❌ **Fake File Content**: Random data doesn't test real file handling (encoding, compression, large files)
❌ **No Failure Modes**: Only graceful departure tested; crash failures would be more realistic

### 5.3 Development Challenges
❌ **Concurrent Debugging**: Debugging 10 nodes simultaneously is complex; log aggregation would help
❌ **Cross-Platform Issues**: Discovering macOS port conflicts late in development was frustrating
❌ **Time Constraints**: Limited time for optimizations and advanced features

### 5.4 Areas for Improvement
**What Could Make This Project Better**:
1. **Real Network Deployment**: Testing on actual distributed machines (cloud VMs)
2. **Failure Injection**: Simulating crashes, network partitions, message loss
3. **Advanced Routing**: Implementing DHT or structured overlay as optional extension
4. **GUI Dashboard**: Visualizing network topology and query propagation in real-time
5. **Dockerization**: Using Docker for easier multi-node deployment

---

## 6. Personal Growth and Reflection

### 6.1 Skills I Want to Develop Further
**Based on this project, I want to improve in**:
- **Distributed Consensus**: Learning Raft, Paxos for consistent state management
- **Structured Overlays**: Implementing DHT (Chord, Kademlia) for efficient routing
- **Network Simulation**: Using tools like ns-3 or Mininet for large-scale testing
- **Observability**: Distributed tracing (OpenTelemetry) and log aggregation (ELK stack)
- **Fault Tolerance**: Implementing crash recovery and state replication

### 6.2 How This Project Changed My Perspective
**Before the project**:
- Thought distributed systems were mostly about networking code
- Underestimated importance of graceful degradation and error handling
- Didn't appreciate trade-offs between simplicity and efficiency

**After the project**:
- Realized distributed systems are more about **design decisions** than coding
- Understood that **failure is normal** in distributed environments
- Learned that **simple designs** can be robust and effective
- Appreciated importance of **metrics and observability** for understanding system behavior

### 6.3 Application to Future Career
**This project prepared me for**:
- Understanding microservices architectures in industry
- Designing fault-tolerant backend systems
- Making informed trade-offs in distributed system design
- Collaborating on large codebases with multiple contributors
- Debugging complex concurrent and networked systems

---

## 7. Final Thoughts

This project was a valuable hands-on introduction to distributed systems. Despite some limitations (localhost testing, simplified failure models), it provided practical experience with real distributed systems challenges: network communication, concurrent programming, protocol design, and performance analysis.

**Key Takeaways**:
1. **Design matters more than code**: Thoughtful architecture reduces implementation complexity
2. **Simple can be robust**: Unstructured flooding works well for small networks
3. **Metrics enable improvement**: You can't optimize what you don't measure
4. **Team collaboration is essential**: Distributed systems are too complex for solo development

**Project Success**: I'm proud of our team's implementation. We successfully met all requirements:
- ✅ 10-node network with file sharing
- ✅ UDP-based flooding search
- ✅ REST API file transfer with integrity verification
- ✅ Graceful node departure and network resilience
- ✅ Comprehensive performance analysis

**Personal Achievement**: This project significantly improved my understanding of distributed systems from theoretical knowledge to practical implementation. I feel confident applying these concepts in future coursework and professional projects.

---

**Overall Rating**: 8.5/10

**Would I do anything differently?**
- Start testing cross-platform earlier
- Implement automated deployment scripts from the beginning
- Add more comprehensive unit tests for protocol message handling
- Explore optional structured routing implementation for comparison

Thank you to my team members for their collaboration and to the instructor for designing this comprehensive learning experience.
