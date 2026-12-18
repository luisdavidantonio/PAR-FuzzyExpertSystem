# Build the report PDF: make (or make clean)
MAIN = par_2_report_SohamChakrabortyLuisDavidLandichoAntonio

all: $(MAIN).pdf

$(MAIN).pdf: $(MAIN).tex references.bib $(wildcard tables/*.tex) $(wildcard figures/*/*.png)
	pdflatex -interaction=nonstopmode -halt-on-error $(MAIN)
	bibtex $(MAIN)
	pdflatex -interaction=nonstopmode -halt-on-error $(MAIN)
	pdflatex -interaction=nonstopmode -halt-on-error $(MAIN)

pages: $(MAIN).pdf
	pdfinfo $(MAIN).pdf | grep Pages

clean:
	rm -f $(MAIN).aux $(MAIN).bbl $(MAIN).blg $(MAIN).log $(MAIN).out $(MAIN).toc $(MAIN).lof $(MAIN).lot

.PHONY: all pages clean
