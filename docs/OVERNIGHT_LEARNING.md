# Overnight Learning System

## Overview

The Overnight Learning System allows Jarvis to learn autonomously by executing diverse queries while you sleep. This builds up procedural memory, discovers tool capabilities, and practices error recovery strategies.

## What Jarvis Learns

### 1. Procedural Memory (Retry Strategies)
- Effective retry strategies for different failure types
- Which approaches work for which contexts
- Confidence scores for learned heuristics
- Pattern recognition for similar problems

### 2. Capability Discovery
- What tools are available and how to use them
- Edge cases and limitations of each tool
- Best practices for tool usage
- Tool combinations that work well together

### 3. Error Recovery Patterns
- How to recover from different error types
- When to escalate to more powerful models
- Graceful degradation strategies
- Boundary conditions and edge cases

### 4. Episodic Memory
- Successful task completions
- Failed attempts and lessons learned
- Interaction patterns that work well
- Context-specific knowledge

## Query Categories

The learning script exercises:

1. **File Exploration** - Finding files, listing directories, pattern matching
2. **Code Analysis** - Searching code, finding functions/classes, pattern detection
3. **Text Processing** - grep, diff, wc, head, tail operations
4. **Research** - Web searches, news headlines, information gathering
5. **Pattern Finding** - Complex searches across codebase
6. **Comparisons** - Diff operations, file comparisons
7. **Challenging Queries** - Edge cases, missing files, invalid inputs
8. **Preference Statements** - Testing memory curator improvements
9. **Capability Discovery** - Learning about available tools

## Usage

### Quick Start

```bash
# Run for 8 hours (default overnight session)
./run_overnight_learning.sh

# Run for 4 hours
./run_overnight_learning.sh 4h

# Run 100 queries
./run_overnight_learning.sh 100
```

### Advanced Usage

```bash
# Run 50 queries with 30-second delays
python scripts/overnight_learning.py --sessions 50 --delay 30

# Run for 8 hours with 45-second delays
python scripts/overnight_learning.py --duration 8h --delay 45

# Run for 30 minutes (quick test)
python scripts/overnight_learning.py --duration 30m --delay 20

# Quick test: 5 queries, 5-second delays
python scripts/overnight_learning.py --sessions 5 --delay 5
```

### Running in Background (Recommended)

Use `screen` or `tmux` to run overnight sessions:

```bash
# Start a screen session
screen -S jarvis_learning

# Run the learning script
./run_overnight_learning.sh

# Detach with Ctrl+A, D
# Session continues running in background

# Reattach later
screen -r jarvis_learning
```

Or use `nohup`:

```bash
nohup ./run_overnight_learning.sh 8h > logs/overnight_$(date +%Y%m%d).log 2>&1 &
```

## Configuration

### Delay Between Queries

Adjust `--delay` to control pacing:

- **5-10 seconds**: Fast learning, high system load
- **30 seconds**: Balanced (default)
- **45-60 seconds**: Gentle, low system load
- **120+ seconds**: Very gentle, overnight with complex queries

### Duration vs Sessions

**Use `--duration` when:**
- Running overnight (want it to stop automatically)
- Time-boxed learning sessions
- Example: `--duration 8h`

**Use `--sessions` when:**
- Want specific number of queries
- Testing new query types
- Example: `--sessions 100`

## Safety Features

### Read-Only Focus
- Most queries use read-only operations (grep, find, read)
- No mass file creation or modification
- Safe to run unattended

### Graceful Shutdown
- Press **Ctrl+C** to stop gracefully
- Completes current query before stopping
- Shows final statistics

### Configurable Delays
- Prevents overwhelming the system
- Gives LLM time to process each query
- Reduces resource contention

### Error Handling
- Catches and logs errors
- Continues with next query on failure
- Tracks success/failure rates

## Output and Logs

### Console Output

```
================================================================================
Query #42: Find all Python files that import logging
================================================================================
✅ VERIFIED

Response: I found 23 Python files that import the logging module...

Retries: 0

📊 Stats: 38✅ / 4❌ (90.5% success)
⏸️  Waiting 30 seconds...
```

### Log Files

When using `run_overnight_learning.sh`, logs are saved to:
```
logs/overnight_learning_YYYYMMDD_HHMMSS.log
```

### Analyzing Results

```bash
# Count successful queries
grep '✅ VERIFIED' logs/overnight_learning_*.log | wc -l

# Count failed queries
grep '❌ NOT VERIFIED' logs/overnight_learning_*.log | wc -l

# Find queries that triggered retries
grep 'Retries:' logs/overnight_learning_*.log | grep -v 'Retries: 0'

# See final statistics
tail -20 logs/overnight_learning_*.log
```

## Expected Results

### After One Night (8 hours, ~480 queries)

**Procedural Memory:**
- 20-50 new retry heuristics learned
- Improved confidence scores on existing strategies
- Better pattern matching for failure types

**Capability Memory:**
- Comprehensive tool usage patterns
- Edge case discoveries
- Tool limitation awareness

**Success Rate:**
- Initial: 60-70%
- After learning: 80-90%
- Indicates improved retry strategies

### After One Week

**Procedural Memory:**
- 100-200 heuristics across diverse contexts
- High-confidence strategies for common patterns
- Specialized strategies for edge cases

**Performance:**
- Faster problem resolution
- Fewer retry attempts needed
- Better tool selection

## Monitoring Progress

### Real-Time Monitoring

```bash
# Watch logs in real-time
tail -f logs/overnight_learning_*.log

# Watch procedural memory growth
watch -n 60 'mysql -h tools -u steve -p"$MYSQL_PWD" jarvis -e "SELECT COUNT(*) FROM procedural_heuristics"'

# Watch success rate
grep -a 'Stats:' logs/overnight_learning_*.log | tail -1
```

### Database Queries

```sql
-- Count procedural heuristics learned
SELECT COUNT(*) FROM procedural_heuristics;

-- Top performing strategies
SELECT effective_strategy, AVG(confidence_score), COUNT(*)
FROM procedural_heuristics
GROUP BY effective_strategy
ORDER BY AVG(confidence_score) DESC;

-- Recent capability memories
SELECT memory_text, confidence, created_at
FROM memories
WHERE memory_type = 'capability'
ORDER BY created_at DESC
LIMIT 10;
```

## Customization

### Adding New Query Types

Edit `scripts/overnight_learning.py` and add to query methods:

```python
def _my_custom_queries(self):
    """My custom query category."""
    return [
        "Query template 1",
        "Query template 2",
        f"Dynamic query with {random.choice(['options'])}",
    ]
```

Then add to `get_random_query()`:

```python
def get_random_query(self) -> str:
    all_queries = (
        self._file_exploration_queries() +
        # ... existing categories ...
        self._my_custom_queries()  # Add your category
    )
    return random.choice(all_queries)
```

### Adjusting Query Distribution

Weight certain query types more heavily:

```python
def get_random_query(self) -> str:
    all_queries = (
        self._file_exploration_queries() +
        self._code_analysis_queries() +
        self._code_analysis_queries() +  # 2x code analysis
        self._challenging_queries() +
        self._challenging_queries() +
        self._challenging_queries()  # 3x challenging
    )
    return random.choice(all_queries)
```

## Best Practices

### 1. Start Small
```bash
# Test with 5 queries first
python scripts/overnight_learning.py --sessions 5 --delay 5

# Then try 30 minutes
python scripts/overnight_learning.py --duration 30m --delay 30

# Finally, full overnight
./run_overnight_learning.sh
```

### 2. Use Screen/Tmux
- Prevents session loss if SSH disconnects
- Can check progress anytime
- Logs are still saved even if you disconnect

### 3. Monitor First Hour
- Check that queries are appropriate
- Verify success rate is reasonable (>50%)
- Ensure no runaway errors

### 4. Review Logs Periodically
- Check for patterns in failures
- Identify queries that need refinement
- Celebrate improved success rates!

### 5. Regular Database Cleanup
```sql
-- Archive old low-confidence heuristics
UPDATE procedural_heuristics
SET is_active = 0
WHERE confidence_score < 0.3
AND last_used_at < DATE_SUB(NOW(), INTERVAL 30 DAY);
```

## Troubleshooting

### High Failure Rate (>50%)

**Possible causes:**
- Queries too difficult
- Tools misconfigured
- LLM model having issues

**Solutions:**
- Reduce challenging query ratio
- Check ollama service status
- Review recent errors in logs

### Script Stops Early

**Possible causes:**
- System resource issues
- Database connection problems
- Ollama timeout

**Solutions:**
- Increase --delay
- Check system resources
- Verify database connectivity

### No Progress in Procedural Memory

**Possible causes:**
- Queries too easy (all succeed)
- Not enough variety
- Procedural memory disabled

**Solutions:**
- Add more challenging queries
- Verify procedural_enabled: true in config
- Check procedural_heuristics table

## Performance Impact

### System Resources

**Expected Usage:**
- CPU: 10-30% average (spikes during LLM calls)
- RAM: +500MB for Jarvis + Ollama usage
- Disk: Minimal (logs only)
- Network: Minimal (local Ollama calls)

**Database:**
- Writes: ~5-10 per query (memories, heuristics)
- Reads: ~10-20 per query (memory retrieval)
- Manageable for overnight sessions

### Timing

With 45-second delays:
- Queries per hour: ~60-80 (including processing time)
- Queries per 8 hours: ~480-640
- Average query time: ~10-20 seconds

## Example Session Output

```
🌙 Starting Overnight Learning Session
Duration: 8h
Log file: logs/overnight_learning_20260110_220000.log

🚀 Starting learning session for 8.0 hours
⏱️  Delay between queries: 45 seconds
🛑 Press Ctrl+C to stop gracefully

================================================================================
Query #1: Find all *.py files in the current directory
================================================================================
✅ VERIFIED

Response: Found 47 Python files in the current directory and subdirectories...

📊 Stats: 1✅ / 0❌ (100.0% success)
⏰ Time remaining: 7:59:30

⏸️  Waiting 45 seconds...

[... continues for 8 hours ...]

================================================================================
🏁 Session Complete!
================================================================================
Total queries: 512
Successful: 437 ✅
Failed: 75 ❌
Success rate: 85.4%
Time elapsed: 8:00:12
================================================================================
```

## Future Enhancements

Potential improvements:

1. **Adaptive Difficulty**: Start easy, increase complexity
2. **Focus Areas**: Spend more time on weak areas
3. **Collaborative Learning**: Multiple Jarvis instances sharing knowledge
4. **Performance Metrics**: Track improvement over time
5. **Smart Scheduling**: Run during off-peak hours automatically

---

**Happy Learning! 🌙🤖**

Let Jarvis learn while you sleep, and wake up to a smarter assistant!
