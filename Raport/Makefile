.PHONY: all clean
all: raport.pdf

raport.pdf: $(wildcard *.tex)
	latexmk -pdf -interaction=nonstopmode -halt-on-error -outdir=build raport.tex
	cp build/raport.pdf raport.pdf

clean:
	rm -rf build
