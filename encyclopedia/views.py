from django.shortcuts import render
from . import util
import markdown2
from django.shortcuts import redirect
import random
from django import forms
from django.shortcuts import HttpResponseRedirect
from django.urls import reverse
from django.core.files.base import ContentFile
from django.core.files.storage import default_storage


def index(request):
    return render(request, "encyclopedia/index.html", {
        "entries": util.list_entries()
    })

def entry(request, title):
    content = util.get_entry(title)    
    if content is None:
        return render(request, "encyclopedia/error.html", {
            "message": "Page not found."
        })
    return render(request, "encyclopedia/entry.html", {
        "title": title,
        "content": markdown2.markdown(content)  #konwertowanie .md do html
    })

def random_page(request):
    entries = util.list_entries()
    random_entry = random.choice(entries)
    return redirect("encyclopedia:entry", title=random_entry)

class NewListArticle(forms.Form):
    title = forms.CharField(label="The title!")
    content = forms.CharField(label="The content of your article!")

class EditArticle(forms.Form):
    content = forms.CharField(
        widget=forms.Textarea,
        label="Content"
    )

def add_page(request):
    if request.method == "POST":
        form = NewListArticle(request.POST)
        if form.is_valid():
            title = form.cleaned_data["title"]
            content = form.cleaned_data["content"]

             # Tworzymy pełną zawartość pliku z tytułem jako nagłówkiem
            full_content = f"# {title}\n\n{content}"

            filename = f"entries/{title}.md"

            # Jeśli chcesz nadpisywać istniejący plik:
            if default_storage.exists(filename):
                return render(request, "encyclopedia/exist.html", {
                    "message1": "Page already exists."
                })
            

            # Zapis pliku .md w entries/
            default_storage.save(filename, ContentFile(full_content))

            return redirect("encyclopedia:entry", title=title)
        else:
            return render(request, "encyclopedia/add.html", {
                "form": form
            })

    return render(request, "encyclopedia/add.html", {
        "form": NewListArticle()
    })

def search(request):
    query = request.GET.get("q", "").strip()

    if not query:
        return redirect("encyclopedia:index")

    entries = util.list_entries()

    # Sprawdzamy ignorując wielkość liter
    for entry in entries:
        if entry.lower() == query.lower():
            return redirect("encyclopedia:entry", title=entry)

    # Szukanie częściowe
    matches = [entry for entry in entries if query.lower() in entry.lower()]

    return render(request, "encyclopedia/search.html", {
        "query": query,
        "matches": matches
    })

def edit_page(request, title):
    if request.method == "POST":
        form = EditArticle(request.POST)
        if form.is_valid():
            content = form.cleaned_data["content"]

            # Tworzymy pełną zawartość pliku z nagłówkiem tytułu
            full_content = content
            
            filename = f"entries/{title}.md"

            if default_storage.exists(filename):
                default_storage.delete(filename)

            default_storage.save(filename, ContentFile(full_content))

            # Po zapisie wracamy do strony artykułu
            return redirect("encyclopedia:entry", title=title)
    else:
        # Jeśli GET – pobieramy aktualną treść artykułu
        content = util.get_entry(title)
        if content is None:
            return render(request, "encyclopedia/error.html", {
                "message": "Page not found."
            })

        # Wypełniamy formularz istniejącą treścią (bez tytułu)
        form = EditArticle(initial={"content": content})

    return render(request, "encyclopedia/edit.html", {
        "form": form,
        "title": title
    })