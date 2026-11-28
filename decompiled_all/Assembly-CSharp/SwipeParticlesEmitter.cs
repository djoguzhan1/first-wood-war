using UnityEngine;

public class SwipeParticlesEmitter : MonoBehaviour
{
	public ParticleEmitter emitter;

	public float baseSpeed = 4f;

	public float swipeVelocityScale = 0.001f;

	private void Start()
	{
		if (!emitter)
		{
			emitter = base.particleEmitter;
		}
		emitter.emit = false;
	}

	public void Emit(FingerGestures.SwipeDirection direction, float swipeVelocity)
	{
		Vector3 forward = direction switch
		{
			FingerGestures.SwipeDirection.Up => Vector3.up, 
			FingerGestures.SwipeDirection.Down => Vector3.down, 
			FingerGestures.SwipeDirection.Right => Vector3.right, 
			_ => Vector3.left, 
		};
		emitter.transform.rotation = Quaternion.LookRotation(forward);
		Vector3 localVelocity = emitter.localVelocity;
		localVelocity.z = baseSpeed * swipeVelocityScale * swipeVelocity;
		emitter.localVelocity = localVelocity;
		emitter.Emit();
	}
}
