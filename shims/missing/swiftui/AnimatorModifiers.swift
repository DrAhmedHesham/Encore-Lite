// View.keyframeAnimator and View.phaseAnimator on the animators of Animators.swift, and View.animation and View.transaction with a body.
//
// The app builds its content around a PlaceholderContentView<Self>. That type has no fields here: the transitions of the
// local baseline pass values of it around as such. What it shows travels in the environment, by the placeholder's type.
import SwiftUI

private struct EncorePlaceholders: EnvironmentKey { static var defaultValue: [ObjectIdentifier: AnyView] { [:] } }
extension EnvironmentValues {
    fileprivate var encorePlaceholders: [ObjectIdentifier: AnyView] {
        get { self[EncorePlaceholders.self] }
        set { self[EncorePlaceholders.self] = newValue }
    }
}

struct EncorePlaceholderReader: View {
    let owner: ObjectIdentifier
    private var table = Environment(\.encorePlaceholders)
    init(owner: ObjectIdentifier) { self.owner = owner }
    var body: some View { table.wrappedValue[owner] }
}

private final class OutsideTransaction { var kept: Transaction? }

@available(iOS 17.0, *)
public struct PlaceholderContentView<Value>: View {
    init() {}
    public var body: some View { EncorePlaceholderReader(owner: ObjectIdentifier(Value.self)) }
}

@available(iOS 17.0, *)
extension View {
    private func encoreShown<V: View>(in view: V) -> some View {
        view.transformEnvironment(\.encorePlaceholders) { $0[ObjectIdentifier(Self.self)] = AnyView(self) }
    }

    // What the body puts around the content has the animation, the content keeps that of the change itself. Without the body ChatGPT drew two
    // rows of buttons over each other, one of which it hides like this (Codex, issue 158).
    public func animation<V: View>(_ animation: Animation?, @ViewBuilder body: (EncoreSwiftUIMissing::PlaceholderContentView<Self>) -> V) -> some View {
        encoreShown(in: body(.init())) { if !$0.disablesAnimations { $0.animation = animation } }
    }
    public func transaction<V: View>(_ transform: @escaping (inout Transaction) -> Void, @ViewBuilder body: (EncoreSwiftUIMissing::PlaceholderContentView<Self>) -> V) -> some View {
        encoreShown(in: body(.init()), transform)
    }
    private func encoreShown<V: View>(in view: V, _ transform: @escaping (inout Transaction) -> Void) -> some View {
        let outside = OutsideTransaction()
        return view.transformEnvironment(\.encorePlaceholders) { $0[ObjectIdentifier(Self.self)] = AnyView(self.transaction { if let kept = outside.kept { $0 = kept } }) }
            .transaction(transform)
            .transaction { outside.kept = $0 }              // asked before those inside
    }

    public func keyframeAnimator<Value>(
        initialValue: Value, trigger: some Equatable,
        @ViewBuilder content: @escaping @Sendable (EncoreSwiftUIMissing::PlaceholderContentView<Self>, Value) -> some View,
        @EncoreSwiftUIMissing::KeyframesBuilder<Value> keyframes: @escaping (Value) -> some EncoreSwiftUIMissing::Keyframes<Value>
    ) -> some View {
        encoreShown(in: EncoreSwiftUIMissing::KeyframeAnimator(initialValue: initialValue, trigger: trigger,
                                                               content: { content(.init(), $0) }, keyframes: keyframes))
    }

    public func keyframeAnimator<Value>(
        initialValue: Value, repeating: Bool = true,
        @ViewBuilder content: @escaping @Sendable (EncoreSwiftUIMissing::PlaceholderContentView<Self>, Value) -> some View,
        @EncoreSwiftUIMissing::KeyframesBuilder<Value> keyframes: @escaping (Value) -> some EncoreSwiftUIMissing::Keyframes<Value>
    ) -> some View {
        encoreShown(in: EncoreSwiftUIMissing::KeyframeAnimator(initialValue: initialValue, repeating: repeating,
                                                               content: { content(.init(), $0) }, keyframes: keyframes))
    }

    public func phaseAnimator<Phase: Equatable>(
        _ phases: some Sequence<Phase>,
        @ViewBuilder content: @escaping (EncoreSwiftUIMissing::PlaceholderContentView<Self>, Phase) -> some View,
        animation: @escaping (Phase) -> Animation? = { _ in .default }
    ) -> some View {
        encoreShown(in: EncoreSwiftUIMissing::PhaseAnimator(phases, content: { content(.init(), $0) }, animation: animation))
    }

    public func phaseAnimator<Phase: Equatable>(
        _ phases: some Sequence<Phase>, trigger: some Equatable,
        @ViewBuilder content: @escaping (EncoreSwiftUIMissing::PlaceholderContentView<Self>, Phase) -> some View,
        animation: @escaping (Phase) -> Animation? = { _ in .default }
    ) -> some View {
        encoreShown(in: EncoreSwiftUIMissing::PhaseAnimator(phases, trigger: trigger, content: { content(.init(), $0) },
                                                            animation: animation))
    }
}
