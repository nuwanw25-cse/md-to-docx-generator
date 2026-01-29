# Overlay-Based Distributed Content Searching System

## Initial Design Report

**Project**: Distributed Content Searching using Overlay Networks
**Team Members**: [Student 1], [Student 2], [Student 3]
**Date**: December 2025

---

## 1. System Overview and Objectives

### 1.1 Project Goals

This project implements a distributed peer-to-peer (P2P) file sharing system where:

- 10+ nodes share 20 files among themselves (3-5 files per node)
- Nodes connect through an unstructured overlay network
- File search uses UDP-based flooding protocol
- File transfer uses REST API with SHA-256 integrity verification
- System supports graceful node departure while maintaining network functionality

### 1.2 Design Philosophy

The system follows a layered, modular architecture prioritizing:

- **Simplicity**: Unstructured topology with minimal routing overhead
- **Reliability**: TCP-based file transfers with cryptographic hash verification
- **Resilience**: Graceful degradation when nodes leave the network
- **Observability**: Comprehensive performance metrics collection

---

## 2. System Architecture

### 2.1 Network Topology

**Type**: Unstructured overlay network

**Formation Process**:

1. Bootstrap Server maintains a registry of active nodes
2. New nodes register and receive 2 random peer addresses
3. Nodes send JOIN messages to received peers
4. Each node maintains 2-4 neighbors in routing table
5. Network diameter: 3-5 hops (for 10-node network)

**Advantages**:

- Simple implementation with low maintenance overhead
- Robust to node failures (no single point of failure beyond bootstrap)
- Natural load distribution across peers

**Trade-offs**:

- Flooding-based search creates message overhead
- No guarantee of finding all copies of a file

### 2.2 Component Architecture

![System Component Architecture - Layered design showing Node components including UDP Listener, REST API Server, Bootstrap Client, Search Engine, File Manager, Statistics Collector, and Routing Table with message flow](img/design_diagram.png)

**Key Components**:

1. **Bootstrap Server** (`bootstrap_server.py`)

   - Centralized registry for node discovery
   - Returns up to 2 random active peers to joining nodes
   - Handles REG, UNREG, PRINT commands
   - Does NOT participate in file search/transfer

2. **Node** (`node.py`)

   - Dual-protocol server: UDP for search, TCP for file transfer
   - Manages neighbor relationships and network topology
   - Coordinates all subsystems

3. **Search Engine** (`search_engine.py`)

   - Implements controlled flooding algorithm
   - TTL-based loop prevention (default: 5 hops)
   - Duplicate query detection using (query_id, originator) pairs
   - Word-boundary matching for partial file name searches

4. **File Manager** (`file_manager.py`)

   - Generates random file content (2-10 MB per file)
   - Computes SHA-256 hashes for integrity verification
   - Manages file storage and retrieval

5. **Routing Table** (`routing_table.py`)

   - Stores neighbor information: (IP, port, username)
   - Provides neighbor selection for query forwarding
   - Handles neighbor addition/removal (JOIN/LEAVE)

6. **Statistics** (`statistics.py`)
   - Real-time tracking: latency, hops, messages, queries
   - CSV logging for performance analysis
   - Metrics: queries received/forwarded/answered, node degree

### 2.3 Communication Protocols

**Bootstrap Protocol (UDP)**:

- Message format: `<length> <COMMAND> <params>`
- Length: 4-digit decimal (includes length field)
- Commands: REG, REGOK, UNREG, UNROK
- Example: `0036 REG 127.0.0.1 5001 node1`

**Overlay Network Protocol (UDP)**:

- JOIN/JOINOK: Add new neighbor
- LEAVE/LEAVEOK: Remove departing neighbor
- SER/SEROK: File search query/response
- ERROR: Generic error indication

**File Transfer Protocol (HTTP/REST)**:

- Endpoint: `GET /download/<filename>`
- Response headers: `X-File-Hash` contains SHA-256
- Content-Type: `application/octet-stream`
- Verification: Client compares received hash with calculated hash

---

## 3. Algorithm Design

### 3.1 File Search (Flooding Algorithm)

```
SEARCH_ALGORITHM(query, originator_ip, originator_port, hops):
    1. Check local files for matches (word-boundary matching)
    2. If matches found:
         Send SEROK to originator with file list
    3. If hops > 0 AND query not seen before:
         Mark query as seen (cache: originator + query_id)
         Decrement hops
         Forward SER to all neighbors
    4. If hops == 0:
         Stop propagation (TTL expired)
```

**Optimizations**:

- Duplicate detection prevents infinite loops
- TTL prevents unbounded flooding
- Immediate response if local match found

**Search Matching**:

- Word-boundary matching: "Lord" matches "Lord of the rings"
- Case-insensitive comparison
- Partial matching: "twilight" matches "Twilight.mp3"

### 3.2 Routing Table Management

```
JOIN_PROCESS(new_node):
    1. Receive JOIN message
    2. Add new_node to routing table
    3. Send JOINOK response
    4. New neighbor now eligible for query forwarding

LEAVE_PROCESS(departing_node):
    1. Receive LEAVE message
    2. Remove node from routing table
    3. Send LEAVEOK response
    4. Network continues with remaining neighbors
```

### 3.3 File Transfer with Integrity Verification

```
DOWNLOAD_PROCESS(filename, peer_ip, peer_port):
    1. Send HTTP GET /download/<filename>
    2. Peer generates random content (2-10 MB)
    3. Peer calculates SHA-256 hash
    4. Peer sends file + hash in response header
    5. Client receives file and header hash
    6. Client calculates hash of received content
    7. Client compares hashes
    8. If match: SUCCESS
       If mismatch: INTEGRITY ERROR
```

---

## 4. Performance Metrics

### 4.1 Metrics Collected

| Metric                | Description                  | Purpose                        |
| --------------------- | ---------------------------- | ------------------------------ |
| **Latency**           | Query resolution time (ms)   | Measure system responsiveness  |
| **Hops**              | Application-level hop count  | Measure search efficiency      |
| **Messages per Node** | Total messages sent/received | Measure communication overhead |
| **Node Degree**       | Number of neighbors          | Measure connectivity           |
| **Queries Received**  | Total queries seen           | Measure network load           |
| **Queries Forwarded** | Queries propagated           | Measure participation          |
| **Queries Answered**  | Queries with local match     | Measure contribution           |

### 4.2 Analysis Approach

**Statistical Analysis**:

- Minimum, Maximum, Average, Standard Deviation
- Cumulative Distribution Functions (CDF) for all metrics

**Comparison Scenarios**:

1. **Full network** (10 nodes): Baseline performance
2. **Degraded network** (8 nodes): Resilience evaluation

**Evaluation Criteria**:

- Network continues functioning after node removal
- Query success rate remains acceptable (>75%)
- Performance degradation is bounded

---

## 5. Implementation Strategy

### 5.1 Development Phases

**Phase 1**: Network Topology Formation

- Bootstrap Server implementation
- Node registration and neighbor discovery
- Routing table management
- JOIN/LEAVE message handling

**Phase 2**: File Search (UDP)

- Flooding algorithm implementation
- Query forwarding and response routing
- Duplicate detection and TTL management
- Word-boundary search matching

**Phase 3**: File Transfer (REST API)

- Flask REST API server
- Random file generation
- SHA-256 hash computation
- Integrity verification

**Phase 4**: Performance Analysis

- Statistics collection infrastructure
- CSV logging implementation
- CDF plot generation
- Comparative analysis before/after node removal

### 5.2 Technology Stack

- **Language**: Python 3.8+
- **Network**: Socket library (UDP), Flask (HTTP/REST)
- **Data Processing**: Pandas, NumPy
- **Visualization**: Matplotlib
- **Hashing**: hashlib (SHA-256)

### 5.3 Testing Strategy

1. **Unit Testing**: Individual component validation
2. **Integration Testing**: Multi-node scenarios (3-5 nodes)
3. **Performance Testing**: Full deployment (10+ nodes)
4. **Resilience Testing**: Node removal scenarios
5. **Automated Testing**: Query batch execution via `queries.txt`

---

## 6. Expected Challenges and Mitigations

| Challenge                                    | Mitigation                                        |
| -------------------------------------------- | ------------------------------------------------- |
| **Network partitioning** after node removal  | Maintain 2-4 neighbors per node for redundancy    |
| **Query flooding overhead**                  | TTL limits maximum propagation                    |
| **Duplicate file search results**            | Application-level result deduplication            |
| **Bootstrap Server single point of failure** | Only required during join; network self-sustains  |
| **Port conflicts** (macOS port 5000)         | Configurable ports via command-line arguments     |
| **Cross-platform compatibility**             | Python standard libraries, explicit path handling |

---

## 7. Conclusion

This design implements a robust, scalable distributed content searching system using proven P2P principles. The unstructured overlay topology with flooding-based search provides simplicity and resilience, while the modular architecture enables independent component development and testing. The comprehensive metrics collection framework supports rigorous performance analysis, allowing evaluation of system behavior under various conditions including node failures.

![System demonstration showing multiple nodes with file search and download capabilities](img/06.file_search.png)

The system balances trade-offs between simplicity (flooding vs. structured routing), reliability (TCP file transfer with integrity checks), and efficiency (TTL-limited propagation). This design is well-suited for small to medium-scale deployments (10-50 nodes) where operational simplicity and fault tolerance are prioritized over message efficiency.
