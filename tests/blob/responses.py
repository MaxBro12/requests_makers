from src.requests_makers.response import ResponseData


simple_status_200 = ResponseData(
    url='test.py',
    status=200,
    headers={},
    json={'ids': [1, 2, 3, 4, 5]}
)


simple_status_404 = ResponseData(
    url='test.py',
    status=404,
    headers={},
    json={'ids': [1, 2, 3, 4, 5]}
)


simple_status_405 = ResponseData(
    url='test.py',
    status=405,
    headers={},
    json={'ids': [1, 2, 3, 4, 5]}
)


simple_json_list = ResponseData(
    url='test.py',
    status=200,
    headers={},
    json=[1, 2, 3, 4, 5]
)

json_to_model_abc = ResponseData(
    url='test.py',
    status=200,
    headers={},
    json={
        'a':True,
        'a2':False,
        'b':'123456789qwertyuiopasdfghjklzxcvbnm,.<>/;:\'"[]{}',
        'c':1.123456,
    },
)



json_to_models_abc = ResponseData(
    url='test.py',
    status=200,
    headers={},
    json=[
        {
            'a':True,
            'a2':False,
            'b':'123456789qwertyuiopasdfghjklzxcvbnm,.<>/;:\'"[]{}',
            'c':1.123456,
        },
        {
            'a':True,
            'a2':False,
            'b':'123456789qwertyuiopasdfghjklzxcvbnm,.<>/;:\'"[]{}',
            'c':1.123456,
        },
        {
            'a':True,
            'a2':False,
            'b':'123456789qwertyuiopasdfghjklzxcvbnm,.<>/;:\'"[]{}',
            'c':1.123456,
        }
    ]
)


json_to_model_inner = ResponseData(
    url='test.py',
    status=200,
    headers={},
    json={
        'a': 123456,
        'inner': {
            'b': 'qwerty'
        }
    }
)
