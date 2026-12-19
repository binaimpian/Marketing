// BLE Tapak Binaan -> fail .ai berlapis
// Cara guna: Illustrator > File > Scripts > Other Script... > pilih fail ini.
// Skrip buka ble-tapak-binaan-layers.svg, tukar setiap kumpulan utama jadi LAYER
// bernama, sembunyi & kunci layer rujukan, kemudian simpan sebagai .ai.
#target illustrator
(function () {
    var here = File($.fileName).parent;
    var svg = File(here + "/ble-tapak-binaan-layers.svg");
    if (!svg.exists) svg = File.openDialog("Pilih ble-tapak-binaan-layers.svg", "*.svg");
    if (!svg) return;

    var doc = app.open(svg);
    var src = doc.layers[0];

    // Cari bekas yang memegang kumpulan "00_..", "01_.." dst.
    function isLayerGroup(it) { return /^\d\d_/.test(it.name); }
    var holder = src;
    while (holder.groupItems.length === 1 && !isLayerGroup(holder.groupItems[0])) {
        holder = holder.groupItems[0];
    }

    var groups = [];
    for (var i = 0; i < holder.groupItems.length; i++) {
        if (isLayerGroup(holder.groupItems[i])) groups.push(holder.groupItems[i]);
    }
    // groupItems[0] = paling atas; proses dari bawah ke atas.
    for (var j = groups.length - 1; j >= 0; j--) {
        var g = groups[j];
        var lyr = doc.layers.add();          // layer baru sentiasa di atas
        lyr.name = g.name;
        g.move(lyr, ElementPlacement.PLACEATBEGINNING);
        if (/^00_/.test(g.name)) { lyr.visible = false; lyr.locked = true; }
        if (/^01_/.test(g.name)) { lyr.locked = true; }
    }
    // Buang layer asal jika sudah kosong
    try { if (src.pageItems.length === 0) src.remove(); } catch (e) {}

    var out = File(svg.parent + "/ble-tapak-binaan-layers.ai");
    var opt = new IllustratorSaveOptions();
    opt.pdfCompatible = true;
    doc.saveAs(out, opt);
    alert("Siap! " + groups.length + " layer dicipta.\nDisimpan: " + out.fsName);
})();
