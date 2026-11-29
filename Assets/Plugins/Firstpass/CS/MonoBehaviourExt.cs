using UnityEngine;

public abstract class MonoBehaviourExt : MonoBehaviour
{
	private SFXEvent _sfx;

	private GameObject _gameObject;

	private Transform _transform;

	private Camera _camera;

	private Animation _animation;

	private Renderer _renderer;

	private Collider _collider;

	private ParticleSystem _particleSystem;

	public SFXEvent sfx
	{
		get
		{
			if (_sfx == null)
			{
				_sfx = GetComponent<SFXEvent>();
			}
			return _sfx;
		}
	}

	public new GameObject gameObject
	{
		get
		{
			if (_gameObject == null)
			{
				_gameObject = base.gameObject;
			}
			return _gameObject;
		}
	}

	public new Transform transform
	{
		get
		{
			if (_transform == null)
			{
				_transform = base.transform;
			}
			return _transform;
		}
	}

	public new Camera camera
	{
		get
		{
			if (_camera == null)
			{
				_camera = base.camera;
			}
			return _camera;
		}
	}

	public new Animation animation
	{
		get
		{
			if (_animation == null)
			{
				_animation = base.animation;
			}
			return _animation;
		}
	}

	public new Renderer renderer
	{
		get
		{
			if (_renderer == null)
			{
				_renderer = base.renderer;
			}
			return _renderer;
		}
	}

	public new Collider collider
	{
		get
		{
			if (_collider == null)
			{
				_collider = base.collider;
			}
			return _collider;
		}
	}

	public new ParticleSystem particleSystem
	{
		get
		{
			if (_particleSystem == null)
			{
				_particleSystem = base.particleSystem;
			}
			return _particleSystem;
		}
	}
}
