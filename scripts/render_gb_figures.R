# Render the GB figures notebook (writes docs/gb/figures/*.png, results/gb/*, analysis/GB_Final_Figures.html)
.libPaths(c('.r-library','../../Genomics/.r-library',.libPaths()))
rmarkdown::render('analysis/GB_Final_Figures.Rmd',quiet=TRUE)
