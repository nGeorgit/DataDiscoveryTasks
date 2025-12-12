import { useState, useEffect, useRef } from 'react'

const API_BASE = 'http://localhost:8000/api'

function App() {
  const [tasks, setTasks] = useState([])
  const [selectedTask, setSelectedTask] = useState(null)
  const [activeTab, setActiveTab] = useState('runner') // 'runner' | 'discovery'

  // Runner State
  const [terminalOutput, setTerminalOutput] = useState('')
  const [isRunning, setIsRunning] = useState(false)
  const terminalRef = useRef(null)

  // Discovery State
  const [files, setFiles] = useState([])
  const [selectedFile, setSelectedFile] = useState('')
  const [fileData, setFileData] = useState(null)
  const [xAxis, setXAxis] = useState('')
  const [yAxis, setYAxis] = useState('')
  const [hoverPoint, setHoverPoint] = useState(null)

  // Cache Ref: { [fileKey]: { timestamp: number, data: object } }
  // fileKey = `${task}/${file}`
  const fileCache = useRef({})

  // Fetch tasks on load
  useEffect(() => {
    fetch(`${API_BASE}/tasks`)
      .then(res => res.json())
      .then(data => {
        setTasks(data)
        if (data.length > 0) setSelectedTask(data[0])
      })
      .catch(err => console.error("Failed to fetch tasks", err))
  }, [])

  // Fetch files when task changes
  useEffect(() => {
    if (!selectedTask) return
    setFiles([])
    setSelectedFile('')
    setFileData(null)
    setTerminalOutput('')

    fetch(`${API_BASE}/tasks/${selectedTask}/files`)
      .then(res => res.json())
      .then(data => {
        setFiles(data)
        if (data.includes('letter-recognition.csv')) setSelectedFile('letter-recognition.csv')
        else if (data.length > 0) setSelectedFile(data[0])
      })
  }, [selectedTask])

  // Fetch data with caching logic
  useEffect(() => {
    if (!selectedTask || !selectedFile) return

    const fileKey = `${selectedTask}/${selectedFile}`

    // Check metadata first
    fetch(`${API_BASE}/tasks/${selectedTask}/files/${selectedFile}/metadata`)
      .then(res => res.json())
      .then(meta => {
        const serverTime = meta.last_modified
        const cached = fileCache.current[fileKey]

        if (cached && cached.timestamp === serverTime) {
          console.log(`Using cached data for ${selectedFile}`)
          setFileData(cached.data)
          updateAxes(cached.data)
        } else {
          console.log(`Fetching new data for ${selectedFile}`)
          fetch(`${API_BASE}/tasks/${selectedTask}/data/${selectedFile}`)
            .then(res => res.json())
            .then(res => {
              // Store in cache
              fileCache.current[fileKey] = {
                timestamp: res.last_modified || serverTime,
                data: res
              }
              setFileData(res)
              updateAxes(res)
            })
        }
      })
      .catch(err => console.error("Error fetching data:", err))
  }, [selectedTask, selectedFile])

  const updateAxes = (data) => {
    const cols = data.columns
    if (cols.length >= 2) {
      // Only set if not already set or invalid
      setXAxis(prev => cols.includes(prev) ? prev : cols[0])
      setYAxis(prev => cols.includes(prev) ? prev : cols[1])
    }
  }

  // Auto-scroll terminal
  useEffect(() => {
    if (terminalRef.current) {
      terminalRef.current.scrollTop = terminalRef.current.scrollHeight
    }
  }, [terminalOutput])

  const runTask = async () => {
    if (!selectedTask || isRunning) return
    setIsRunning(true)
    setTerminalOutput(prev => prev + `> Starting task: ${selectedTask}...\n`)

    try {
      const response = await fetch(`${API_BASE}/tasks/${selectedTask}/run`)
      const reader = response.body.getReader()
      const decoder = new TextDecoder()

      while (true) {
        const { value, done } = await reader.read()
        if (done) break
        const text = decoder.decode(value)
        setTerminalOutput(prev => prev + text)
      }
    } catch (e) {
      setTerminalOutput(prev => prev + `\nError: ${e.message}\n`)
    } finally {
      setIsRunning(false)
      setTerminalOutput(prev => prev + `\n> Task finished.\n`)
    }
  }

  // Visualization Logic
  const renderChart = () => {
    if (!fileData || !xAxis || !yAxis) return <div className="placeholder-text">Select Data to Visualize</div>

    const data = fileData.data
    const xValues = data.map(d => Number(d[xAxis]) || 0)
    const yValues = data.map(d => Number(d[yAxis]) || 0)

    const dataXMin = Math.min(...xValues)
    const dataXMax = Math.max(...xValues)
    const dataYMin = Math.min(...yValues)
    const dataYMax = Math.max(...yValues)

    // Heuristic: If data appears normalized (between 0 and 1), force [0, 1] scale for consistent comparison
    // Otherwise use data bounds with some padding
    const isNormalized = dataXMin >= -0.01 && dataXMax <= 1.01 && dataYMin >= -0.01 && dataYMax <= 1.01

    const xMin = isNormalized ? 0 : dataXMin
    const xMax = isNormalized ? 1 : dataXMax
    const yMin = isNormalized ? 0 : dataYMin
    const yMax = isNormalized ? 1 : dataYMax

    const xRange = xMax - xMin || 1
    const yRange = yMax - yMin || 1

    // Assign colors to classes
    const classCol = fileData.columns[fileData.columns.length - 1]
    const classes = [...new Set(data.map(d => d[classCol]))] // Assume last col is class
    const colorMap = {}

    // Use Golden Angle approximation to generate distinct colors
    classes.forEach((c, i) => {
      const hue = (i * 137.508) % 360 // Golden angle to maximize separation
      colorMap[c] = `hsl(${hue}, 85%, 60%)`
    })

    return (
      <div className="chart-container">
        <svg viewBox="0 0 400 300" className="scatter-plot"
          onMouseLeave={() => setHoverPoint(null)}>
          {/* Axes lines */}
          <line x1="40" y1="260" x2="380" y2="260" stroke="#555" strokeWidth="1" />
          <line x1="40" y1="20" x2="40" y2="260" stroke="#555" strokeWidth="1" />

          {/* Points */}
          {data.map((row, i) => {
            const cx = 40 + ((Number(row[xAxis]) - xMin) / xRange) * 340
            const cy = 260 - ((Number(row[yAxis]) - yMin) / yRange) * 240
            const cls = row[classCol]
            return (
              <circle
                key={i}
                cx={cx}
                cy={cy}
                r={hoverPoint === i ? "4" : "2"}
                fill={colorMap[cls]}
                opacity={hoverPoint === i ? "1" : "0.7"}
                onMouseEnter={(e) => {
                  const rect = e.target.getBoundingClientRect();
                  setHoverPoint({
                    i,
                    x: rect.x + rect.width / 2,
                    y: rect.y,
                    data: row
                  })
                }}
              />
            )
          })}

          {/* Axis Min/Max Labels (SVG Text) */}
          <text x="40" y="275" fill="#8899ac" fontSize="10" textAnchor="middle">{xMin.toFixed(2)}</text>
          <text x="380" y="275" fill="#8899ac" fontSize="10" textAnchor="middle">{xMax.toFixed(2)}</text>
          <text x="35" y="260" fill="#8899ac" fontSize="10" textAnchor="end" alignmentBaseline="middle">{yMin.toFixed(2)}</text>
          <text x="35" y="20" fill="#8899ac" fontSize="10" textAnchor="end" alignmentBaseline="middle">{yMax.toFixed(2)}</text>

        </svg>

        {hoverPoint && typeof hoverPoint === 'object' && (
          <div className="tooltip" style={{
            left: hoverPoint.x, // Client coords from rect
            top: hoverPoint.y,
            position: 'fixed' // Fixed because we used getBoundingClientRect
          }}>
            <div style={{ fontWeight: 'bold', marginBottom: '2px' }}>Class: {hoverPoint.data[classCol]}</div>
            <div>{xAxis}: {Number(hoverPoint.data[xAxis]).toFixed(4)}</div>
            <div>{yAxis}: {Number(hoverPoint.data[yAxis]).toFixed(4)}</div>
          </div>
        )}

        <div className="legend">
          {classes.map(c => (
            <div key={c} className="legend-item">
              <span className="dot" style={{ backgroundColor: colorMap[c] }}></span>
              {c}
            </div>
          ))}
        </div>
        <div className="axis-labels">
          <span className="y-label">{yAxis}</span>
          <span className="x-label">{xAxis}</span>
        </div>
      </div>
    )
  }

  return (
    <div className="app-container">
      <nav className="sidebar">
        <h2>Projects</h2>
        <ul className="task-list">
          {tasks.map(task => (
            <li key={task}
              className={selectedTask === task ? 'active' : ''}
              onClick={() => setSelectedTask(task)}>
              {task}
            </li>
          ))}
        </ul>
      </nav>

      <main className="main-content">
        <header className="top-bar">
          <h1>{selectedTask || "Select a Project"}</h1>
          <div className="tabs">
            <button className={activeTab === 'runner' ? 'active' : ''} onClick={() => setActiveTab('runner')}>Terminal Runner</button>
            <button className={activeTab === 'discovery' ? 'active' : ''} onClick={() => setActiveTab('discovery')}>Data Discovery</button>
          </div>
        </header>

        <div className="content-area">
          {activeTab === 'runner' && (
            <div className="runner-view">
              <div className="controls">
                <button className="run-btn" onClick={runTask} disabled={!selectedTask || isRunning}>
                  {isRunning ? 'Running...' : 'Run Pipeline'}
                </button>
              </div>
              <div className="terminal" ref={terminalRef}>
                <pre>{terminalOutput || "Ready to run..."}</pre>
              </div>
            </div>
          )}

          {activeTab === 'discovery' && (
            <div className="discovery-view">
              <div className="controls-bar">
                <select value={selectedFile} onChange={e => setSelectedFile(e.target.value)}>
                  {files.map(f => <option key={f} value={f}>{f}</option>)}
                </select>
                <select value={xAxis} onChange={e => setXAxis(e.target.value)}>
                  {fileData?.columns.map(c => <option key={c} value={c}>{c}</option>)}
                </select>
                <select value={yAxis} onChange={e => setYAxis(e.target.value)}>
                  {fileData?.columns.map(c => <option key={c} value={c}>{c}</option>)}
                </select>
              </div>
              {renderChart()}
            </div>
          )}
        </div>
      </main>
    </div>
  )
}

export default App
