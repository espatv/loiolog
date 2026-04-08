items = []

def addDirectoryItem(handle, url, listitem, isFolder=False, totalItems=0):
    items.append({"url": url, "listitem": listitem, "isFolder": isFolder})
    return True

def endOfDirectory(handle, succeeded=True, updateListing=False, cacheToDisc=True):
    pass
