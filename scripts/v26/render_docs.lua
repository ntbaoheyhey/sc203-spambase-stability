-- Keep long source citations readable in the compact Vietnamese notes.
function Table(el)
  if #el.colspecs == 2 then
    el.colspecs = {{pandoc.AlignLeft, 0.18}, {pandoc.AlignLeft, 0.82}}
  end
  return el
end

function Code(el)
  if FORMAT:match('latex') then
    local source = pandoc.write(pandoc.Pandoc({pandoc.Plain({el})}), 'latex')
    source = source:gsub('/','/\\allowbreak{}'):gsub('\\_', '\\_\\allowbreak{}')
    return pandoc.RawInline('latex', source)
  end
end
