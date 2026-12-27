ItemEvents.tooltip(event => {
    let trial = /^gateways:sdbf_dr4_(arid|infernal|woodland|oceanic|convergence)_trial$/;
    event.addAdvanced('gateways:gate_pearl', (stack, advanced, lines) => {
        let tag = stack.getNbt();
        if (!tag || !tag.contains('gateway')) return;
        let match = trial.exec(String(tag.getString('gateway')));
        if (!match) return;
        lines.add(1, Text.translatable('info.kubejs.dr4_trial.place').color(0xBBA4FA));
        lines.add(2, Text.translatable('info.kubejs.dr4_trial.' + match[1]).color(0xEAC38B));
    });
});
