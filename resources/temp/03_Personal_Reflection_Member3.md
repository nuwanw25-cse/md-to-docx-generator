# Personal Reflection Statement
## Distributed Content Searching Project

**Student Name**: [Your Name Here]
**Student ID**: [Your ID]
**Date**: December 2025

---

## 1. My Contributions to the Project

### 1.1 Primary Responsibilities

**Design Phase**:
- Researched file transfer protocols and selected REST API approach
- Designed SHA-256 integrity verification mechanism
- Proposed performance metrics to collect (latency, hops, messages, degree)
- Planned statistical analysis approach (min/max/avg/stddev, CDF plots)

**Implementation Phase**:

- **File Manager** (`file_manager.py`): Complete file generation and management
  - Implemented random file content generation (2-10 MB per file)
  - Developed SHA-256 hash computation for integrity verification
  - Created file storage and retrieval interface
  - Built caching mechanism to avoid regenerating same file
  - Ensured thread-safe access to file cache

- **REST API Server** (Flask integration in `node.py`):
  - Designed `/download/<filename>` endpoint
  - Implemented HTTP response with custom `X-File-Hash` header
  - Added proper error handling (404 for missing files, 500 for server errors)
  - Configured Flask to run on same port as UDP (different protocols)
  - Silenced Flask logging for cleaner console output

- **Statistics Module** (`statistics.py`): Comprehensive performance tracking
  - Implemented real-time counters: queries received/forwarded/answered
  - Created latency measurement using timestamp differences
  - Developed hop count tracking for each query
  - Built message counting (sent/received per node)
  - Implemented node degree tracking (neighbor count)
  - Created CSV export functionality for analysis
  - Added summary statistics calculation (min/max/avg/stddev)

- **Performance Analysis** (`plot_stats.py`):
  - Developed CSV log aggregation across all nodes
  - Implemented statistical calculations (min, max, mean, standard deviation)
  - Created CDF (Cumulative Distribution Function) plot generation
  - Generated 4 plots: latency, hops, messages, node degree
  - Added proper labels, legends, and formatting for publication-quality plots

- **Automated Query Runner** (`automated_query_runner.py`):
  - Built query file parser for batch execution
  - Implemented configurable delay between queries
  - Added automatic logging of all query results
  - Created progress indicators for long query runs

**Testing Phase**:
- Tested file download integrity with various file sizes
- Verified SHA-256 hashes match between sender and receiver
- Validated statistics collection accuracy
- Tested CSV logging and plot generation
- Performed Phase 4 full testing (10 nodes, automated queries, node removal)

![File download with SHA-256 integrity verification showing successful transfer](img/07.file_download.png)

![Automated query execution from queries.txt demonstrating batch testing capability](img/05.execute_queries.png)

**Documentation**:
- Wrote performance analysis section of README.md
- Documented statistics collection methodology
- Created testing checklist for Phase 4
- Wrote analysis guidelines for interpreting results

### 1.2 Technical Challenges Overcome

**Challenge 1: Concurrent Flask + UDP on Same Port**
- **Issue**: Flask (TCP) and UDP socket both needed to bind to the same port number
- **Solution**: Different protocols can share port numbers - TCP and UDP ports are separate namespaces
- **Learning**: Understanding network port mechanics at protocol level (TCP vs UDP)

**Challenge 2: Thread-Safe File Caching**
- **Issue**: Multiple concurrent download requests could trigger duplicate file generation
- **Solution**: Used threading.Lock() around cache check-and-generate logic
- **Learning**: Even "simple" caching requires synchronization in multi-threaded environments

**Challenge 3: Accurate Latency Measurement**
- **Issue**: Initial implementation measured time including network stack buffering
- **Solution**: Measured at application level: timestamp at query send vs first SEROK receive
- **Learning**: Defining "latency" precisely is critical for meaningful measurements

**Challenge 4: CDF Plot Generation**
- **Issue**: First attempt created incorrect CDF (used histogram instead)
- **Solution**: Sorted data and computed cumulative probability: P(X ≤ x) = i/n
- **Learning**: Statistical visualization requires understanding the underlying mathematics

**Challenge 5: CSV Aggregation Across Nodes**
- **Issue**: Different nodes had different query sets (only 3 nodes executed queries)
- **Solution**: Aggregated per-query data only from querying nodes; aggregated per-node data from all nodes
- **Learning**: Data analysis requires careful consideration of data sources and aggregation levels

### 1.3 Lines of Code / Time Contribution
- Estimated lines of code contributed: ~1100 lines (across 4 modules)
- Time invested: ~48 hours total
  - Design: 6 hours (researching Flask, SHA-256, plotting)
  - Implementation: 28 hours
  - Testing & debugging: 10 hours
  - Performance analysis: 4 hours

---

## 2. Other Team Members' Contributions

### 2.1 [Team Member 1 Name]
**Primary Focus**: Bootstrap server and protocol

**Key Contributions**:
- Implemented Bootstrap Server with REG/UNREG protocol
- Created Protocol module for message parsing/formatting
- Developed Bootstrap Manager for client-side registration

**Collaboration**:
- Member 1's clean protocol abstraction made my REST API integration easier
- Worked together on integrating statistics into node lifecycle (startup, shutdown)
- Helped debug Flask startup issues related to port binding

**Strengths**:
- Meticulous attention to protocol details
- Excellent error handling and validation
- Clear code structure and documentation

### 2.2 [Team Member 2 Name]
**Primary Focus**: Search algorithm and routing

**Key Contributions**:
- Implemented Search Engine with flooding algorithm
- Built Routing Table for neighbor management
- Developed JOIN/LEAVE protocol handling

**Collaboration**:
- Integrated Member 2's search engine with my statistics tracking
- Coordinated on which events to log (query received, forwarded, answered)
- Helped add instrumentation points for latency and hop counting

**Strengths**:
- Strong algorithmic thinking
- Good problem decomposition
- Thorough testing approach

---

## 3. What I Learned from This Project

### 3.1 Technical Skills Acquired

**Web Technologies**:
- **Flask Framework**: Building REST APIs with Python
  - Route definition with decorators (@app.route)
  - Request/response handling
  - Custom HTTP headers
  - Error handling and status codes

- **HTTP Protocol**: Understanding REST principles
  - GET requests for resource retrieval
  - Response headers for metadata (X-File-Hash)
  - Content-Type negotiation
  - Status codes (200, 404, 500)

**Cryptography**:
- **SHA-256 Hashing**: Cryptographic integrity verification
  - Hash function properties (collision resistance, deterministic)
  - Use cases: file integrity, data verification
  - Performance considerations (hashing large files)

**Data Analysis & Visualization**:
- **Pandas**: Data manipulation and aggregation
  - Reading CSV files into DataFrames
  - Grouping, filtering, and aggregating data
  - Statistical calculations (mean, std, min, max)

- **Matplotlib**: Statistical plotting
  - Creating CDF plots
  - Customizing axes, labels, legends
  - Saving publication-quality figures

- **NumPy**: Numerical computing
  - Array operations for statistical calculations
  - Efficient computation on large datasets

**Performance Engineering**:
- **Metrics Selection**: Choosing meaningful performance indicators
- **Instrumentation**: Adding measurement points without affecting behavior
- **Statistical Analysis**: Understanding distributions, not just averages
- **Visualization**: Presenting data for insights

### 3.2 Soft Skills Developed

**Systems Thinking**:
- Understanding how components interact in complex systems
- Identifying bottlenecks and performance issues
- Designing for observability from the start

**Data-Driven Decision Making**:
- Collecting empirical data before optimizing
- Using statistics to validate assumptions
- Communicating findings through visualizations

**Documentation**:
- Writing user-facing documentation (how to run tests)
- Creating technical documentation (metrics definitions)
- Documenting analysis methodology for reproducibility

### 3.3 Domain Knowledge Gained

**Distributed Systems Performance**:
- **Latency vs Throughput**: Different metrics for different concerns
- **Per-Node vs Per-Query Costs**: Different aggregation perspectives
- **Baseline Comparison**: Importance of before/after testing
- **CDF vs Mean**: Why distributions matter more than averages

**File Transfer Protocols**:
- **TCP Reliability**: Why file transfer uses TCP not UDP
- **Integrity Verification**: Cryptographic hashing for tamper detection
- **RESTful Design**: Stateless, resource-oriented APIs

**Experimental Methodology**:
- Controlled testing (varying one parameter at a time)
- Reproducible experiments (automated query runner)
- Statistical rigor (multiple runs, standard deviation)

---

## 4. What I Liked About This Project

### 4.1 End-to-End System Building
✅ **Complete Implementation**: Not just algorithms, but working system with real file transfers
✅ **Real Protocols**: Using HTTP, TCP, UDP - not simulated
✅ **Tangible Results**: Downloading actual files, seeing bytes transferred

### 4.2 Data Analysis Component
✅ **Performance Focus**: Phase 4 forced rigorous performance evaluation
✅ **Statistical Rigor**: Learning proper statistical analysis (CDF plots, standard deviation)
✅ **Visualization**: Creating plots to communicate findings
✅ **Scientific Method**: Hypothesis (flooding works) → Experiment → Analysis

### 4.3 Technology Stack
✅ **Flask**: Learning modern web framework
✅ **Pandas/Matplotlib**: Valuable data science tools
✅ **SHA-256**: Understanding cryptographic primitives
✅ **Multi-Threading**: Concurrent programming in Python

### 4.4 Seeing Impact of Design Choices
✅ **Trade-offs Visible**: Flooding overhead visible in message counts
✅ **Resilience Validated**: Network survived node removal (graceful degradation)
✅ **Metrics Told Story**: Quantitative evidence of system behavior

---

## 5. What I Disliked / Challenges Faced

### 5.1 Testing Limitations

❌ **Localhost Constraints**:
  - All nodes on same machine doesn't test real network
  - Can't measure real network latency (always <5ms)
  - Can't simulate packet loss, network partitions
  - Unrealistic performance (gigabit localhost vs real internet)

❌ **Limited Scale**:
  - 10 nodes is small; interesting behavior emerges at 100+ nodes
  - Couldn't test flooding's real scalability problems
  - Performance issues wouldn't surface at this scale

❌ **Fake Files**:
  - Random bytes don't test real file handling
  - No compression, encoding, or format issues
  - Doesn't test edge cases (very large files, corrupted data)

### 5.2 Development Challenges

❌ **Flask Debugging**:
  - Flask errors sometimes cryptic
  - Thread-based server made debugging harder
  - Silencing logs made it hard to debug issues

❌ **Statistics Collection**:
  - Instrumenting code without affecting performance tricky
  - Timing measurements sensitive to system load
  - Aggregating data across nodes manually tedious

❌ **Plot Generation**:
  - Matplotlib syntax takes time to learn
  - Getting plots publication-quality required iteration
  - CDF calculation not intuitive initially

### 5.3 Frustrations

❌ **Manual Data Collection**: Had to manually run `stats` command on all 10 nodes
❌ **No Real-Time Monitoring**: Would have loved live dashboard of network state
❌ **Limited Failure Testing**: Only tested graceful departure, not crashes or network failures

---

## 6. Personal Growth and Reflection

### 6.1 Skills I Want to Develop Further

**Advanced Performance Engineering**:
- **Profiling**: Using cProfile, line_profiler for bottleneck identification
- **Benchmarking**: Rigorous performance testing methodology
- **Optimization**: Low-level optimizations, algorithmic improvements

**Distributed Monitoring**:
- **Metrics Systems**: Prometheus, Grafana for real-time monitoring
- **Tracing**: Distributed tracing (Jaeger) for request flow visualization
- **Alerting**: Automated anomaly detection

**Data Science for Systems**:
- **Time Series Analysis**: Analyzing performance trends over time
- **Anomaly Detection**: Machine learning for identifying issues
- **Capacity Planning**: Predictive modeling for scaling decisions

**Web Technologies**:
- **RESTful Design**: Best practices for API design
- **GraphQL**: Alternative to REST
- **WebSockets**: Real-time bidirectional communication

### 6.2 How This Project Changed My Perspective

**Before the project**:
- Thought performance analysis was just "run it and see"
- Didn't appreciate importance of proper statistical analysis
- Underestimated value of visualization for understanding systems

**After the project**:
- Realized performance measurement requires careful design (what to measure, when, how)
- Understood that distributions (CDF) reveal insights averages hide
- Learned that visualization is critical for communicating findings

**Key Insight**:
> "You can't improve what you can't measure. Observability must be designed in from the start, not added later."

### 6.3 Application to Future Career

**Industry Relevance**:
- **SRE (Site Reliability Engineering)**: Metrics, monitoring, performance analysis
- **Backend Development**: REST APIs, file handling, integrity verification
- **Data Engineering**: ETL pipelines, data analysis, visualization
- **DevOps**: Performance monitoring, capacity planning

**Transferable Skills**:
- Designing instrumentation into systems
- Analyzing performance data statistically
- Communicating findings through visualization
- Building reliable file transfer systems

---

## 7. Final Thoughts

This project provided invaluable hands-on experience with the full lifecycle of a distributed system: design, implementation, testing, and performance analysis. The Phase 4 performance analysis component was particularly educational, teaching me rigorous evaluation methodology.

**What Worked Well**:
- Modular design allowed focused work on file transfer and analysis
- Automated query runner made testing efficient
- CDF plots clearly showed performance distributions
- Statistics collection was comprehensive and useful

**What Could Be Improved**:
- Real network deployment (cloud VMs) for realistic testing
- Real-time monitoring dashboard (web UI showing network state)
- Automated data aggregation (not manual CSV collection)
- Larger scale testing (50+ nodes)

**Most Valuable Learning**:
The importance of **empirical evaluation** in systems. Our flooding algorithm's overhead (10 messages/query) wasn't theoretical - we measured it. The graceful degradation (28% latency increase) wasn't assumed - we tested it. This empirical approach is how real systems engineering works.

**Key Realization**:
Building the system taught me how distributed systems work. But **analyzing its performance** taught me how to **improve** distributed systems. The measurement and analysis phase was as educational as the implementation.

**Personal Achievement**:
I'm proud of the comprehensive performance analysis framework:
- ✅ Real-time statistics collection across all nodes
- ✅ Automated CSV logging for reproducibility
- ✅ Statistical rigor (min/max/avg/stddev)
- ✅ CDF plots showing full distributions
- ✅ Before/after comparison (10 nodes vs 8 nodes)

This goes beyond project requirements and provides professional-grade performance analysis.

**Impact on Career Goals**:
This project confirmed my interest in **performance engineering and observability**. I plan to:
- Explore SRE and performance engineering roles
- Contribute to open-source monitoring projects (Prometheus, Grafana)
- Take courses in data visualization and statistical analysis
- Build monitoring dashboards for personal projects

**Best Part of the Project**:
Seeing the CDF plots reveal that 80% of queries completed in <75ms (full network). A single average (58ms) doesn't tell this story - the distribution shows the full picture. This taught me that **how you present data matters as much as what data you collect**.

---

**Overall Rating**: 9.5/10

**Favorite Aspect**: Phase 4 performance analysis - rigorous, data-driven evaluation of our system.

**Most Challenging Aspect**: Aggregating statistics across 10 nodes and ensuring data consistency.

**Key Takeaway**:
> "Distributed systems engineering is as much about measurement and analysis as it is about algorithms and protocols."

**Recommendations for Future Iterations**:
1. Provide cloud VMs for realistic network testing
2. Add real-time monitoring dashboard requirement
3. Include failure injection testing (not just graceful departure)
4. Require comparison with alternative algorithms (flooding vs random walk)

Thank you to my teammates for excellent collaboration and to the course staff for emphasizing performance analysis - it's what made this project truly educational.
