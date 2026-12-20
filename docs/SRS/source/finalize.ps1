param([string]$Docx, [string]$Pdf)
# Opens the generated SRS in Word, fills the table of contents, lists and page numbers, saves, and exports the PDF.
$ErrorActionPreference = 'Stop'
$word = New-Object -ComObject Word.Application
$word.Visible = $false
$word.DisplayAlerts = 0
try {
    $doc = $word.Documents.Open($Docx, $false, $false)
    for ($i = 0; $i -lt 2; $i++) {
        $null = $doc.Fields.Update()
        foreach ($toc in $doc.TablesOfContents) {
            $toc.Update()
            $toc.Range.ParagraphFormat.SpaceBefore = 0
            $toc.Range.ParagraphFormat.SpaceAfter = 0
            $toc.Range.ParagraphFormat.LineSpacingRule = 0
            $toc.Range.Font.Size = 9.5
        }
        foreach ($sec in $doc.Sections) {
            foreach ($hdr in $sec.Headers) { $null = $hdr.Range.Fields.Update() }
        }
        $doc.Repaginate()
    }
    foreach ($toc in $doc.TablesOfContents) { $toc.UpdatePageNumbers() }
    $doc.Save()
    $doc.ExportAsFixedFormat($Pdf, 17, $false, 0, 0, 1, 1, 0, $true, $true, 1)
    "pages: " + $doc.ComputeStatistics(2)
    $doc.Close($false)
}
finally {
    $word.Quit()
    [System.Runtime.Interopservices.Marshal]::ReleaseComObject($word) | Out-Null
}
