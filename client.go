package main

import (
	"fmt"
	"net/http"
)

func main() {
	// Le decimos a Go que sirva el archivo HTML
	http.HandleFunc("/", func(w http.ResponseWriter, r *http.Request) {
		http.ServeFile(w, r, "index.html")
	})

	fmt.Println("Cliente 'Tecnología' corriendo en http://localhost:8081")
	// Iniciamos el servidor del cliente en el puerto 8081
	http.ListenAndServe(":8081", nil)
}
