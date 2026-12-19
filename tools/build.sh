xcrun clang++ -std=c++20 -O3 -fobjc-arc -framework Metal -framework Foundation tools/film.mm -o film.new && mv film.new film
