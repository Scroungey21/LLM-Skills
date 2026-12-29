// SoundLab.jslib - Passes messages between the mixer page and SoundLab.cs. Goes under Assets/Plugins.
mergeInto(LibraryManager.library, {
  SoundLabListen: function (namePointer) {
    var name = UTF8ToString(namePointer);
    window.addEventListener("message", function (e) {
      // Only from the page that this game is served beside.
      if (e.origin !== location.origin || typeof e.data !== "string") return;
      SendMessage(name, "Answer", e.data);
    });
  },
  SoundLabTell: function (jsonPointer) {
    parent.postMessage(JSON.parse(UTF8ToString(jsonPointer)), location.origin);
  }
});
