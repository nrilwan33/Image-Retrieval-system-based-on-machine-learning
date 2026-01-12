const dropArea = document.getElementById('drop-area')
const fileInput = document.getElementById('fileElem')
const previewImg = document.getElementById('preview-img')
const chooseBtn = document.getElementById('choose-btn')
const searchBtn = document.getElementById('search-btn')
const clearBtn = document.getElementById('clear-btn')
const fileNameEl = document.getElementById('file-name')
const resultsGrid = document.getElementById('results-grid')
const processingEl = document.getElementById('processing')

;['dragenter','dragover','dragleave','drop'].forEach(evt=>{
  dropArea.addEventListener(evt, preventDefaults, false)
})
function preventDefaults(e){e.preventDefault();e.stopPropagation()}

;['dragenter','dragover'].forEach(evt=>{
  dropArea.addEventListener(evt, ()=>dropArea.classList.add('dragover'), false)
})
;['dragleave','drop'].forEach(evt=>{
  dropArea.addEventListener(evt, ()=>dropArea.classList.remove('dragover'), false)
})

dropArea.addEventListener('drop', handleDrop, false)
fileInput.addEventListener('change', handleFiles, false)
chooseBtn.addEventListener('click', ()=>fileInput.click())
searchBtn.addEventListener('click', doSearch)
clearBtn.addEventListener('click', clearSelection)

let currentFile = null

function handleDrop(e){
  const dt = e.dataTransfer
  const files = dt.files
  if(files && files[0]){
    handleFile(files[0])
  }
}

function handleFiles(){
  if(fileInput.files && fileInput.files[0]) handleFile(fileInput.files[0])
}

function handleFile(file){
  if(!file.type.startsWith('image/')) return alert('Unsupported file')
  currentFile = file
  const reader = new FileReader()
  reader.onload = e=>{
    previewImg.src = e.target.result
    previewImg.style.display = 'block'
    fileNameEl.textContent = file.name
    searchBtn.style.display = 'inline-block'
    clearBtn.style.display = 'inline-block'
  }
  reader.readAsDataURL(file)
}

async function doSearch(){
  if(!currentFile) return
  processingEl.style.display = 'flex'
  resultsGrid.innerHTML = ''
  const fd = new FormData()
  fd.append('image', currentFile)
  try{
    const res = await fetch('/search', {method:'POST', body:fd})
    const data = await res.json()
    if(data.error){
      alert(data.error)
    } else {
      renderResults(data.results)
    }
  }catch(err){
    alert('Search failed')
  }
  processingEl.style.display = 'none'
}

function sanitizePath(p){
  // normalize and get the last two path components: category/file
  const parts = p.replaceAll('\\\\','/').split('/').filter(Boolean)
  if(parts.length >= 2){
    const tail = parts.slice(-2).join('/')
    return tail
  }
  return parts.join('/')
}

function renderResults(results){
  resultsGrid.innerHTML = ''
  results.slice(0,10).forEach(r=>{
    const tail = sanitizePath(r.path)
    const card = document.createElement('div')
    card.className = 'card'
    const img = document.createElement('img')
    const url = '/images/' + encodeURI(tail)
    img.src = url
    img.loading = 'lazy'

    const meta = document.createElement('div')
    meta.className = 'meta'
    const label = document.createElement('div')
    label.textContent = tail
    label.style.color = 'var(--muted)'

    const scoreRow = document.createElement('div')
    scoreRow.className = 'score-row'
    const scoreText = document.createElement('strong')
    scoreText.textContent = Number(r.score).toFixed(3)
    const barWrap = document.createElement('div')
    barWrap.className = 'score-bar'
    const fill = document.createElement('div')
    fill.className = 'score-fill'
    // score is similarity (1.0 highest). width in percent
    const pct = Math.max(0, Math.min(1, Number(r.score))) * 100
    fill.style.width = pct + '%'
    barWrap.appendChild(fill)
    scoreRow.appendChild(scoreText)
    scoreRow.appendChild(barWrap)

    meta.appendChild(label)
    meta.appendChild(scoreRow)

    card.appendChild(img)
    card.appendChild(meta)
    resultsGrid.appendChild(card)
  })
}

function clearSelection(){
  currentFile = null
  previewImg.src = '#'
  previewImg.style.display = 'none'
  fileNameEl.textContent = 'No file chosen'
  searchBtn.style.display = 'none'
  clearBtn.style.display = 'none'
}
